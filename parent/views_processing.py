import asyncio
import threading

import aiohttp
import gc
import multiprocessing
import os
import tempfile
import time
import uuid

from asgiref.sync import sync_to_async
from django.conf import settings
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.db import close_old_connections
from django.shortcuts import render
import tracemalloc

from storages.backends.s3 import S3File

from image_generator.models import ImageGeneratorOptions
from parent.aws_lambda_generic import upload_base64
from parent.forms import ImageAsUrlCheck
from parent.models import UsageCost, UploadedImage, TimeTaken, User
from parent.utility_functions import get_images_list_from_post_request, base64_image_verified, time_to_log_in, \
    get_model_class_fields_with_default_values, decode_base64_file, get_model_instance_fields_with_values, \
    create_image_from_url_save_to_db, verify_images, print_memory_allocation, encode_to_base64, write_file, \
    create_image_from_url_save_to_db_filenames
from parent.views import is_authenticated, change_credits_of_uuid, get_current_credits_of_user, lower_credits_of_user, \
    generate_private_s3_url


async def perform_action_generic(request, app_name, aws_lambda_or_runpod_function, app_model_options, store_uploaded,
                                 additional_fields=None, app_cost=None):
    try:
        if request.method == 'POST':
            gc.collect()
            print_memory_allocation('perform action beginning')

            if not app_cost:
                usage_cost = await UsageCost.objects.aget(name=app_name)
                app_cost = usage_cost.cost

            images = await get_images_list_from_post_request(request)
            print(f'images len: {len(images)}')
            print(images)
            thumbnails = await get_images_list_from_post_request(request, name='thumbnail')
            print(thumbnails)

            if not thumbnails:
                thumbnails = images

            res = await verify_images(images, thumbnails)
            if res.get('processing_error'):
                return render(request, 'processing_error.html', {'processing_error': res.get('processing_error')})

            uuid = request.POST.get('uuid')
            print(f'uuid: {uuid}')

            print_memory_allocation('after verification')

            if not await is_authenticated(request):
                return await process_unauthenticated(request, aws_lambda_or_runpod_function, app_model_options, images,
                                                     uuid, app_cost, app_name, additional_fields=additional_fields)
            else:
                return await process_authenticated(request, aws_lambda_or_runpod_function, app_model_options, images,
                                                   thumbnails, app_cost, app_name,
                                                   store_uploaded=store_uploaded, additional_fields=additional_fields)
    except Exception as e:
        print(e)
        return render(request, 'processing_error.html', {'processing_error': f'{str(e)[:50]}...'})


async def process_unauthenticated(request, aws_lambda_or_runpod_function, app_model_options, images, uuid, app_cost,
                                  app_name, additional_fields):
    print('User is not authenticated')
    t1 = time.time()

    if await time_to_log_in(uuid, app_cost):
        return render(request, 'please_login.html')

    await change_credits_of_uuid(uuid, app_cost)

    uploaded_urls = []

    for image in images:
        try:
            if image.startswith('http'):
                uploaded_urls.append(image)
                continue
        except Exception as e:
            if "object has no attribute 'startswith'" in str(e):
                try:
                    image = await encode_to_base64(image)
                    uploaded = await upload_base64(image)
                    uploaded_url = uploaded.get('image_url')
                    if not uploaded_url:
                        image = await encode_to_base64(image)
                        uploaded = await upload_base64(image)
                        uploaded_url = uploaded.get('image_url')
                    if not uploaded_url:
                        await change_credits_of_uuid(uuid, -app_cost)
                        return render(request, 'processing_error.html',
                                      {'processing_error': 'Please login to upload such a big image'})
                    uploaded_urls.append(uploaded_url)
                except Exception as e:
                    await change_credits_of_uuid(uuid, -app_cost)
                    return render(request, 'processing_error.html',
                                  {'processing_error': 'Please login to upload such a big image'})

    options = await get_model_class_fields_with_default_values(app_model_options)

    body = {
        "input_image_urls": uploaded_urls,
        "options": options,
    }

    if additional_fields:
        body.update(additional_fields)

    processed = await aws_lambda_or_runpod_function(body)
    output_thumbnail_url = processed.get('thumbnail_url')
    if not output_thumbnail_url:
        processed = await aws_lambda_or_runpod_function(body)
        output_thumbnail_url = processed.get('thumbnail_url')
    if not output_thumbnail_url:
        await change_credits_of_uuid(uuid, -app_cost)
        return render(request, 'processing_error.html',
                      {'processing_error': 'Error occurred while processing image'})

    output_image_urls = []
    output_thumbnail_urls = []

    if type(output_thumbnail_url) == str:
        output_thumbnail_urls.append(output_thumbnail_url)
        output_image_urls.append(processed.get('output_image_url'))
    else:
        for i in range(len(output_thumbnail_url)):
            output_thumbnail_urls.append(output_thumbnail_url[i])
            output_image_urls.append(processed.get('output_image_url')[i])

    print('Done processing action')
    t2 = time.time()
    await create_time_taken_instance(app_name, t2 - t1)

    gc.collect()

    import uuid
    return render(request, 'processed_image.html',
                  {
                      'result_images': [
                          {
                              'output_thumbnail_url': output_thumbnail_urls[i],
                              'output_image_url': output_image_urls[i],
                              'id': f'processed-{str(uuid.uuid4())[0:8]}',
                          } for i in range(len(output_image_urls))
                      ],
                      'is_authenticated': True,
                      'app_name': app_name,
                  })


async def process_authenticated(request, aws_lambda_or_runpod_function, app_model_options, images, thumbnails, app_cost,
                                app_name, store_uploaded=False, additional_fields=None):
    print('User is authenticated')
    t1 = time.time()
    if not additional_fields:
        additional_fields = {}

    @sync_to_async
    def get_user():
        user = User.objects.get(
            id=additional_fields.get('user_id') if additional_fields.get('user_id') else request.user.id)
        return user

    user = await get_user()

    if request:
        request.user = user
    print('user inside process_authenticated', user.username)

    if await get_current_credits_of_user(user) < app_cost:
        print('not enough credits')
        if request:
            return render(request, 'please_buy_credits.html')
        else:
            return 'not enough credits'

    await lower_credits_of_user(user, app_cost)

    uploaded_urls = []
    uploaded_images = []
    content_thumbnails = []

    print('images before perform_upload inside process_authenticated: ', images)
    res = await perform_upload(user, app_name, 'user_uploaded', images, thumbnails, uploaded_urls, uploaded_images,
                               content_thumbnails)

    if res.get('processing_error'):
        print('processing_error: ', res.get('processing_error'))
        if request:
            return render(request, 'processing_error.html', {'processing_error': res.get('processing_error')})
        else:
            return res.get('processing_error')

    # check if app_model_options is a model class or an instance
    from django.db import models
    if isinstance(app_model_options, list):
        options = {}
        for app_model_option in app_model_options:
            if isinstance(app_model_option, models.Model):
                options.update(await get_model_instance_fields_with_values(app_model_option))
            else:
                options.update(await get_model_instance_fields_with_values(
                    (await app_model_option.objects.aget_or_create(user=user))[0]))
    elif isinstance(app_model_options, models.Model):
        options = await get_model_instance_fields_with_values(app_model_options)
    else:
        options = await get_model_instance_fields_with_values(
            (await app_model_options.objects.aget_or_create(user=user))[0])

    body = {
        "input_image_urls": uploaded_urls,
        "options": options,
        "persistent": True,
    }

    if additional_fields:
        body.update(additional_fields)

    processed = await aws_lambda_or_runpod_function(body)

    if not body.get('text_result'):
        output_thumbnail_url = processed.get('thumbnail_url')
        if not output_thumbnail_url:
            processed = await aws_lambda_or_runpod_function(body)
            output_thumbnail_url = processed.get('thumbnail_url')
        if not output_thumbnail_url:
            await lower_credits_of_user(user, -app_cost)

            if request:
                return render(request, 'processing_error.html',
                              {'processing_error': 'Error occurred while processing image'})
            else:
                return 'Error occurred while processing image'

        output_image_urls = []
        output_thumbnail_urls = []
        if type(output_thumbnail_url) == str:
            output_thumbnail_urls.append(output_thumbnail_url)
            output_image_urls.append(processed.get('output_image_url'))
        else:
            for i in range(len(output_thumbnail_url)):
                output_thumbnail_urls.append(output_thumbnail_url[i])
                output_image_urls.append(processed.get('output_image_url')[i])

        tasks = []
        for output_image_url, output_thumbnail_url in zip(output_image_urls, output_thumbnail_urls):
            tasks.append(
                create_image_from_url_save_to_db_filenames(output_image_url, output_thumbnail_url, user,
                                                           app_name))

        for task in tasks:
            await task

    print('Done processing action')
    t2 = time.time()
    await create_time_taken_instance(app_name, t2 - t1)

    gc.collect()
    print_memory_allocation('after processing')

    if not body.get('text_result'):
        print('result:', processed)

        if not body.get('output_image_urls_only'):
            if processed.get('prompt', None):
                gen_options = await ImageGeneratorOptions.objects.aget(user=user)
                gen_options.prompt = processed.get('prompt')
                await gen_options.asave()

            if request:
                return render(request, 'processed_image.html',
                              {
                                  'result_images': [
                                      {
                                          'output_thumbnail_url': output_thumbnail_urls[i],
                                          'output_image_url': output_image_urls[i],
                                          'prompt': processed.get('prompt', ''),
                                          'id': f'processed-{str(uuid.uuid4())[0:8]}',
                                      } for i in range(len(output_image_urls))
                                  ],
                                  'is_authenticated': True,
                                  'app_name': app_name,
                              })
            else:
                return output_image_urls
        else:
            return output_image_urls

    else:
        if request:
            return render(request, 'processed_text.html',
                      {'result': processed, 'app_name': app_name, 'is_authenticated': True})
        else:
            return processed


def remove_if_already_uploaded(request, content_thumbnails):
    for thumbnail in content_thumbnails:
        if thumbnail['base_thumbnail_short'] in request.session.get('base_thumbnails_short', []):
            thumbnail['uploaded_image'].delete()
        else:
            request.session['base_thumbnails_short'] = request.session.get('base_thumbnails_short', []) + [
                thumbnail['base_thumbnail_short']]


async def perform_save_to_db_only(request, app_name, type):
    print('perform_save_only_generic')
    try:
        if request.method == 'POST':
            images = await get_images_list_from_post_request(request)
            thumbnails = await get_images_list_from_post_request(request, name='thumbnail')

            additional_json = None
            if request.POST.get('psd') and request.POST.get('layers'):
                additional_json = {
                    'psd': request.POST.get('psd'),
                    'layers': request.POST.get('layers'),
                }
                print('additional_json: ', additional_json)

            print('images: ', images)
            print('thumbnails: ', thumbnails)

            res = await verify_images(images, thumbnails)
            if res.get('processing_error'):
                print('processing_error: ', res.get('processing_error'))
                return render(request, 'processing_error.html', {'processing_error': res.get('processing_error')})

            uploaded_urls = []
            uploaded_images = []
            content_thumbnails = []
            uploaded_urls_thumbnails = []

            print('thumbnails: ', thumbnails)
            await perform_upload(request.user, app_name, type, images, thumbnails, uploaded_urls, uploaded_images,
                                 content_thumbnails, uploaded_urls_thumbnails)

            tasks = []
            for output_image_url, output_thumbnail_url in zip(uploaded_urls, uploaded_urls_thumbnails):
                tasks.append(
                    create_image_from_url_save_to_db_filenames(output_image_url, output_thumbnail_url, request.user,
                                                               app_name, type, additional_json))

            for task in tasks:
                await task

            return render(request, 'processed_image.html',
                          {
                              'result_images': [
                                  {
                                      'output_thumbnail_url': uploaded_urls_thumbnails[i],
                                      'output_image_url': uploaded_urls[i],
                                      'id': f'processed-{str(uuid.uuid4())[0:8]}',
                                  } for i in range(len(uploaded_urls))
                              ],
                              'is_authenticated': True,
                              'app_name': app_name,
                          })

    except Exception as e:
        print(e)
        return render(request, 'processing_error.html', {'processing_error': f'{str(e)[:50]}...'})


async def perform_upload(user, app_name, type, images, thumbnails, uploaded_urls, uploaded_images,
                         content_thumbnails, uploaded_urls_thumbnails=[]):
    content_imgs = []
    print_memory_allocation('perform upload start')
    try:
        for image in images:
            try:
                if image.startswith('http'):
                    uploaded_urls.append(image)
                    continue
            except Exception as e:
                if "object has no attribute 'startswith'" in str(e):
                    content_imgs.append(image)

        for thumbnail in thumbnails:
            try:
                if thumbnail.startswith('http'):
                    uploaded_urls_thumbnails.append(thumbnail)
                    continue
            except Exception as e:
                if "object has no attribute 'startswith'" in str(e):
                    print('thumbnail.name: ', thumbnail.name)
                    content_thumbnails.append({'content_thumbnail': thumbnail, 'base_thumbnail_short': thumbnail.name})
    except Exception as e:
        print(e)
        return {'processing_error': str(e)[:100]}

    uploaded_images_names = []
    uploaded_thumbnails_names = []

    print_memory_allocation('perform upload after urls from content imgs selection')

    async def upload_image(content_img, content_thumbnail):
        lf1 = tempfile.NamedTemporaryFile()
        for chunk in content_img.chunks():
            lf1.write(chunk)

        lf2 = tempfile.NamedTemporaryFile()
        for chunk in content_thumbnail['content_thumbnail'].chunks():
            lf2.write(chunk)

        uploaded_image = await UploadedImage.objects.acreate(user=user, type=type, app_name=app_name)

        def upload_image_sync():
            uploaded_image.image.save(content_img.name, lf1)
            uploaded_image.thumbnail.save(content_thumbnail['content_thumbnail'].name, lf2)

        await sync_to_async(upload_image_sync)()

        uploaded_image_name = uploaded_image.image.name
        print(f'uploaded_image_name: {uploaded_image_name}')
        uploaded_images.append(uploaded_image)
        uploaded_images_names.append(uploaded_image_name)
        uploaded_thumbnail_name = uploaded_image.thumbnail.name
        uploaded_thumbnails_names.append(uploaded_thumbnail_name)
        content_thumbnail['uploaded_image'] = uploaded_image

        close_old_connections()

    tasks = []
    for content_img, content_thumbnail in zip(content_imgs, content_thumbnails):
        tasks.append(upload_image(content_img, content_thumbnail))

    for task in tasks:
        await task

    print_memory_allocation('perform upload after upload_image')

    for uploaded_image_name in uploaded_images_names:
        url = sync_to_async(generate_private_s3_url)(uploaded_image_name)
        uploaded_urls.append(await url)

    for uploaded_thumbnail_name in uploaded_thumbnails_names:
        url = sync_to_async(generate_private_s3_url)(uploaded_thumbnail_name)
        uploaded_urls_thumbnails.append(await url)

    print_memory_allocation('perform upload end')

    return {}


async def create_time_taken_instance(app_name, time_taken):
    print(f'create_time_taken_instance: {app_name} - {time_taken}')
    await TimeTaken.objects.acreate(app_name=app_name, time_taken=time_taken)
