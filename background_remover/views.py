import base64
import time
import threading

from asgiref.sync import sync_to_async
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render

from background_remover.forms import BackgroundRemoverOptionsForm
from background_remover.models import BackgroundRemoverOptions
from parent.models import UUID, UsageCost, UploadedImage, UserProfile
from parent.utility_functions import decode_base64_file, create_image_from_url_save_to_db, base64_image_verified, \
    delete_from_aws, time_to_log_in, get_model_class_fields_with_default_values, get_model_instance_fields_with_values

from django.conf import settings
from parent.aws_lambda_generic import upload_base64
from background_remover.aws_lambda import remove_background
from parent.views import is_authenticated, change_credits_of_uuid, get_current_credits_of_user, lower_credits_of_user


async def htmx_options_form(request):
    if request.method == 'GET':
        if not await is_authenticated(request):
            options_form = BackgroundRemoverOptionsForm()
            return render(request, 'background_remover/options_form.html',
                          {'options_form': options_form, 'is_authenticated': False})

        options = await BackgroundRemoverOptions.objects.aget_or_create(user=request.user)
        options_form = BackgroundRemoverOptionsForm(instance=options[0])

        return render(request, 'background_remover/options_form.html',
                      {'options_form': options_form, 'is_authenticated': True})

    elif request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in to change settings.")

        options = await BackgroundRemoverOptions.objects.aget_or_create(user=request.user)
        options_form = BackgroundRemoverOptionsForm(request.POST, instance=options[0])

        if options_form.is_valid():
            await sync_to_async(options_form.save)()
            return render(request, 'background_remover/options_form.html',
                          {'options_form': options_form, 'is_authenticated': True})
        else:
            return render(request, 'background_remover/options_form.html',
                          {'options_form': options_form, 'is_authenticated': True})


async def perform_action(request):
    try:
        if request.method == 'POST':
            usage_cost = await UsageCost.objects.aget(name='background_remover')
            app_cost = usage_cost.cost

            if not await base64_image_verified(request.POST.get('image')):
                return render(request, 'processing_error.html',
                              {'processing_error': 'Selected file is broken or not an image'})

            uuid = request.POST.get('uuid')
            print(f'uuid: {uuid}')

            if not await is_authenticated(request):
                return await process_unauthenticated(request, uuid, app_cost)
            else:
                return await process_authenticated(request, app_cost)
    except Exception as e:
        print(e)
        return render(request, 'processing_error.html', {'processing_error': str(e)[:100]})


async def process_unauthenticated(request, uuid, app_cost):
    print('User is not authenticated')

    if await time_to_log_in(uuid, app_cost):
        return render(request, 'please_login.html')

    await change_credits_of_uuid(uuid, app_cost)

    uploaded = await upload_base64(request.POST.get('image'))
    uploaded_url = uploaded.get('image_url')
    if not uploaded_url:
        uploaded = await upload_base64(request.POST.get('image'))
        uploaded_url = uploaded.get('image_url')
    if not uploaded_url:
        await change_credits_of_uuid(uuid, -app_cost)
        return render(request, 'processing_error.html',
                      {'processing_error': 'Error occurred while uploading image'})

    options = await get_model_class_fields_with_default_values(BackgroundRemoverOptions)

    processed = await remove_background({"input_image_url": uploaded_url, "options": options})
    thumbnail_base64 = processed.get('thumbnail_base64')
    if not thumbnail_base64:
        processed = await remove_background({"input_image_url": uploaded_url, "options": options})
        thumbnail_base64 = processed.get('thumbnail_base64')
    if not thumbnail_base64:
        await change_credits_of_uuid(uuid, -app_cost)
        return render(request, 'processing_error.html',
                      {'processing_error': 'Error occurred while processing image'})

    thumbnail_base64 = f'data:image/png;base64,{thumbnail_base64}'

    output_image_url = processed.get('output_image_url')

    print('Done processing action')

    return render(request, 'processed_image.html',
                  {
                      'thumbnail_base64': thumbnail_base64,
                      'output_image_url': output_image_url,
                  })


async def process_authenticated(request, app_cost):
    print('User is authenticated')

    try:
        content_img = await decode_base64_file(request.POST.get('image'))
        content_thumbnail = await decode_base64_file(request.POST.get('thumbnail'))
    except Exception as e:
        print(e)
        return render(request, 'processing_error.html', {'processing_error': str(e)[:100]})

    if await get_current_credits_of_user(request.user) < app_cost:
        return render(request, 'please_buy_credits.html')

    await lower_credits_of_user(request.user, app_cost)

    uploaded_image = await UploadedImage.objects.acreate(user=request.user, image=content_img,
                                                         thumbnail=content_thumbnail,
                                                         type='user_uploaded',
                                                         app_name='background_remover')
    uploaded_image_name = uploaded_image.image.name
    print(f'uploaded_image_name: {uploaded_image_name}')
    uploaded_image_url = uploaded_image.image.url
    print(f'uploaded_image_url: {uploaded_image_url}')

    options = await get_model_instance_fields_with_values(
        (await BackgroundRemoverOptions.objects.aget_or_create(user=request.user))[0])

    body = {
        "uploaded_image_name": uploaded_image_name,  # available in S3
        "uploaded_bucket_name": settings.AWS_STORAGE_BUCKET_NAME,
        "uploaded_root_folder": 'media',
        "options": options,
    }
    processed = await remove_background(body)
    thumbnail_base64 = processed.get('thumbnail_base64')
    if not thumbnail_base64:
        processed = await remove_background(body)
        thumbnail_base64 = processed.get('thumbnail_base64')
    if not thumbnail_base64:
        await lower_credits_of_user(request.user, -app_cost)
        return render(request, 'processing_error.html',
                      {'processing_error': 'Error occurred while processing image'})

    thumbnail_base64 = f'data:image/png;base64,{thumbnail_base64}'
    thumbnail_content_processed = await decode_base64_file(thumbnail_base64)

    output_image_url = processed.get('output_image_url')
    print('Done processing action')

    thread = threading.Thread(target=create_image_from_url_save_to_db,
                              args=(output_image_url, thumbnail_content_processed, request.user,
                                    'background_remover'), daemon=True)
    thread.start()

    thread2 = threading.Thread(target=uploaded_image.delete, args=(), daemon=True)
    thread2.start()

    return render(request, 'processed_image.html',
                  {
                      'thumbnail_base64': thumbnail_base64,
                      'output_image_url': output_image_url,
                      'id': uploaded_image.id,
                      'is_authenticated': True,
                  })
