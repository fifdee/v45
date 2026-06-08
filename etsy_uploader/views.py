import datetime
import gc
import json
import threading
import time
import re

import aiohttp
import asyncio
import pkce as pkce
import uuid
import tracemalloc

from asgiref.sync import sync_to_async, async_to_sync
from django.core.mail import send_mail
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.conf import settings
from django.utils.timezone import now

from image_crop.models import ImageCropOptions
from image_upscale.models import ImageUpscaleOptions
from parent.aws_lambda_generic import send_request_to_aws, aws_invoke_lambda
from parent.models import UsageCost, UserProfile, UploadedImage, AdminSetting, User
from parent.runpod_generic import send_request_to_runpod
from parent.utility_functions import base64_image_verified, get_images_list_from_post_request, verify_images, \
    get_model_instance_fields_with_values, print_memory_allocation, get_filename_from_url, set_session_item
from parent.views import get_user_profile, specific_page, is_authenticated, \
    set_images_from_server_chosen_option_generic, get_images_from_server_chosen_option_generic, is_admin, \
    get_current_credits_of_user, generate_private_s3_url, get_user_id, get_user_email
from parent.views_processing import perform_action_generic, perform_upload, process_authenticated
from pinterest.models import PinterestToken
from .aws_lambda import etsy_uploader_process_aws, etsy_uploader_get_tags_aws, etsy_uploader_size_check, \
    etsy_uploader_get_tags_v2_aws, etsy_uploader_get_description_aws, etsy_uploader_get_tags3_aws, \
    etsy_uploader_get_description2_aws
from .etsy_preset_defaults import create_preview_image_defaults, get_preset_defaults
from .forms import ImageAsUrlCheckNoThumbnail, EtsyPresetForm, EtsyPreviewImageForm, ConnectedShopsForm, \
    EtsyPaidStorageForm, EtsyBulkUploadPresetForm, EtsyListingTypeForm, EtsyShippingProfileForm, VariationForm, \
    EtsyReturnPolicyForm, EtsyUploadFrequencyForm, EtsyUploadAddImmediatelyForm, EtsyPersonalizationForm, \
    EtsyProcessingProfileForm
from .models import EtsyToken, EtsyPreset, EtsyPreviewImage, EtsyConnectedShop, EtsyUploaderOptions, PaidStorageFile, \
    BulkUploadQueueElement, BulkUploadStatus, BulkUploadError, EtsyUploaderNotice
from .utils import send_request, get_preset_form, refresh_custom_json_links, refresh_custom_json_links_models, \
    get_urls_from_paid_storage_not_zip, remove_from_paid_storage, get_delay_in_hours
import asyncio
from django.db import transaction, DatabaseError
from asgiref.sync import sync_to_async
from aiobotocore.session import get_session

from .variation_properties import variation


async def resume_queue(request):
    if not await is_authenticated(request):
        return HttpResponse("You must be logged in.")

    upload_status = await BulkUploadStatus.objects.aget(user=request.user)
    upload_status.status = 'ok'
    upload_status.message = ''
    await upload_status.asave()

    await proceed_with_queue(request)

    return HttpResponse('Queue resumed')


async def proceed_with_queue(request):
    upload_status, created = await BulkUploadStatus.objects.aget_or_create(user=request.user,
                                                                           defaults={'status': 'ok', 'message': ''})

    if upload_status.status == 'ok':
        this_run_ids = []

        while await BulkUploadQueueElement.objects.filter(user=request.user, status='processing').acount() < 5 and \
                await BulkUploadQueueElement.objects.filter(user=request.user, status='waiting').acount() > 0:

            print('proceed_with_queue: loop')
            chosen_shop_name = None
            if upload_status.upload_frequency:
                if upload_status.upload_frequency != 'asap':
                    delay = get_delay_in_hours(upload_status.upload_frequency)

                    def get_shop_names():
                        return list(
                            BulkUploadQueueElement.objects.filter(user=request.user, status='waiting').values_list(
                                'shop_name', flat=True).distinct())

                    shop_names = await sync_to_async(get_shop_names)()

                    for shop_name in shop_names:
                        if upload_status.last_listing_created_at.get(shop_name):
                            listing_created_at = datetime.datetime.strptime(
                                upload_status.last_listing_created_at[shop_name], "%Y-%m-%d %H:%M:%S")

                            if (datetime.datetime.now() - listing_created_at).total_seconds() / 3600 >= delay:
                                chosen_shop_name = shop_name
                                break
                        else:
                            chosen_shop_name = shop_name
                            break

                    if not chosen_shop_name:
                        break

            try:
                queue_element = await process_next_element(request, chosen_shop_name)
                # If no element was found, break the loop
                if not queue_element:
                    break

                shop_name = queue_element.shop_name

                r = await proceed_next_from_queue(request, queue_element.id)
                this_run_ids.append(queue_element.id)

                if 'error' in r:
                    upload_status.status = 'error'
                    upload_status.message = r
                    await upload_status.asave()

                    user_email = await get_user_email(request.user)
                    message = f"""Hello,
                    Bulk listing creator stopped because of this error: {r}
                    This message was sent automatically.
                    If you need further assistance, you can reply to this email.
                    support@v45.org"""
                    await sync_to_async(send_mail)(subject="Bulk listing creator status", message=message,
                                                   from_email="support@v45.org",
                                                   recipient_list=[user_email])

                    break

                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                upload_status.last_listing_created_at[shop_name] = timestamp
                await upload_status.asave()

            except DatabaseError as e:
                print(f"Database error: {e}")
                await asyncio.sleep(1)  # Optional: back off before retrying
                continue  # Retry the loop in case of database errors


@sync_to_async
def process_next_element(request, chosen_shop_name):
    with transaction.atomic():
        # Select the first 'waiting' element and update its status atomically

        if chosen_shop_name:
            queue_element = BulkUploadQueueElement.objects.select_for_update(skip_locked=True).filter(
                user=request.user, status='waiting', shop_name=chosen_shop_name).first()
        else:
            queue_element = BulkUploadQueueElement.objects.select_for_update(skip_locked=True).filter(
                user=request.user, status='waiting').first()

        if queue_element:
            BulkUploadQueueElement.objects.filter(id=queue_element.id).update(status='processing',
                                                                              processing_started_at=now())

    return queue_element


async def proceed_next_from_queue(request, queue_element_id):
    print('proceed_next_from_queue', queue_element_id)
    try:
        queue_element = await BulkUploadQueueElement.objects.aget(id=queue_element_id, user=request.user)
    except BulkUploadQueueElement.DoesNotExist:
        print(f'queue element with id {queue_element_id} does not exist')
        return 'ok'

    user_profile = await get_user_profile(request.user)
    preset_options_instance = await EtsyPreset.objects.aget(user_profile=user_profile,
                                                            name=queue_element.preset_name)
    preset_options_instance_id = preset_options_instance.id

    res = await refresh_token_if_old(
        await EtsyToken.objects.aget(user_profile=user_profile, shop_name=queue_element.shop_name))
    if 'error' in res:
        print('error refreshing token inside proceed_next_from_queue:', res)
        queue_element.status = 'waiting'
        await queue_element.asave()
        return f"error: {res['error']}"

    images = queue_element.designs_urls

    preview_images_options = []
    async for e in EtsyPreviewImage.objects.filter(etsy_preset=preset_options_instance):
        preview_images_options.append(await get_model_instance_fields_with_values(e))

    user_token = await EtsyToken.objects.aget(user_profile=user_profile, shop_name=queue_element.shop_name)
    paid_storage = (await EtsyUploaderOptions.objects.aget(user=request.user)).paid_storage

    pinterest_integrated, no_banner = False, False
    try:
        pinterest_token = await PinterestToken.objects.aget(user_profile=user_profile)
    except PinterestToken.DoesNotExist:
        pinterest_token = None
    if pinterest_token:
        if pinterest_token.access_token:
            pinterest_integrated = True
            if pinterest_token.no_banner:
                no_banner = True

    additional_fields = {
        "access_token": user_token.access_token,
        "shop_id": user_token.shop_id,
        "shipping_profile_id": user_token.chosen_shipping_profile,
        "processing_profile_id": user_token.chosen_processing_profile,
        "return_policy": user_token.chosen_return_policy,
        "queue_element_id": queue_element_id,
        "preview_images_options": preview_images_options,
        "text_result": True,
        "paid_storage": paid_storage,
        "user_id": request.user.id,
        "user_email": await get_user_email(request.user),
        "is_admin": await is_admin(request),
        "pinterest_integrated": pinterest_integrated,
        "no_banner": no_banner,
    }

    psd_mockups = []
    for preview_image_option in preview_images_options:
        if preview_image_option['type'] == 'psd':
            psd_mockups.append(True)

    usage_cost = await UsageCost.objects.aget(name='etsy_uploader')
    app_cost = usage_cost.cost + 10 * len(psd_mockups)

    if preset_options_instance.upscale:
        upscale_cost_instance = await UsageCost.objects.aget(name='image_upscale')
        app_cost = app_cost + upscale_cost_instance.cost * len(images)
        upscale_model_instance, created = await ImageUpscaleOptions.objects.aget_or_create(user=request.user)
        upscale_model = upscale_model_instance.model
        additional_fields['upscale_model'] = upscale_model

    if preset_options_instance.crop:
        crop_cost_instance = await UsageCost.objects.aget(name='image_crop')
        app_cost = app_cost + crop_cost_instance.cost * len(images)
        crop_model_instance, created = await ImageCropOptions.objects.aget_or_create(user=request.user)
        crop_options = await get_model_instance_fields_with_values(crop_model_instance)
        additional_fields['crop_options'] = crop_options

    if preset_options_instance.no_preview_images:  # 10 credits less
        app_cost = app_cost - 10
        additional_fields['no_preview_images'] = True

    if no_banner and not preset_options_instance.no_preview_images:
        app_cost += 5

    if await get_current_credits_of_user(request.user) < app_cost:
        print('not enough credits to continue')
        queue_element.status = 'waiting'
        await queue_element.asave()
        return 'error: not enough credits to continue'

    additional_fields['app_cost'] = app_cost

    def process(queue_element_id, preset_options_instance_id, images, app_cost, user_id, additional_fields):
        # update title, tags and description beginning
        user = User.objects.get(id=user_id)

        try:
            queue_element = BulkUploadQueueElement.objects.get(id=queue_element_id)
        except BulkUploadQueueElement.DoesNotExist:
            print(f'queue element with id {queue_element_id} does not exist')
            return 'ok'
        preset_options_instance = EtsyPreset.objects.get(id=preset_options_instance_id)

        body_for_description = {"input_image_urls": images, "resize": True, "preset_name": preset_options_instance.name}
        description_result = async_to_sync(etsy_uploader_get_description2_aws)(body_for_description)
        if 'error' in description_result or 'description' not in description_result:
            description_result = async_to_sync(etsy_uploader_get_description2_aws)(body_for_description)
            if 'error' in description_result or 'description' not in description_result:
                print('description error in bulk upload', description_result)
                BulkUploadError.objects.create(user=user, error=description_result)
                queue_element.delete()
                return 'ok'

        body_for_title_tags = {"description": description_result['description'], "title_part": '',
                               "keywords": preset_options_instance.keywords}
        title_tags_result = async_to_sync(etsy_uploader_get_tags3_aws)(body_for_title_tags)
        if 'error' in title_tags_result or 'tags' not in title_tags_result or 'title' not in title_tags_result:
            title_tags_result = async_to_sync(etsy_uploader_get_tags3_aws)(body_for_title_tags)
            if 'error' in title_tags_result or 'tags' not in title_tags_result or 'title' not in title_tags_result:
                print('getting tags error in bulk upload', title_tags_result)
                BulkUploadError.objects.create(user=user, error=title_tags_result)
                queue_element.delete()
                return 'ok'

        preset_options_instance.short_description = description_result['description']

        try:
            preset_options_instance.title = title_tags_result['title']
            for i, tag in enumerate(title_tags_result['tags']):
                setattr(preset_options_instance, f'tag{i + 1}', tag)

            preset_options_instance.resize_value = None

        except KeyError:
            queue_element.delete()
            print('error saving tags in bulk upload:', title_tags_result)
            BulkUploadError.objects.create(user=user, error=title_tags_result)
            return 'ok'

        print('user inside process, before process_authenticated', user.username)
        async_to_sync(process_authenticated)(request, etsy_uploader_process_aws,
                                             preset_options_instance,
                                             images, [], app_cost, 'etsy_uploader', store_uploaded=False,
                                             additional_fields=additional_fields)

    print('user before process', request.user.username)
    user_id = request.user.id
    threading.Thread(target=process,
                     args=(queue_element_id, preset_options_instance_id, images, app_cost, user_id, additional_fields),
                     daemon=True).start()

    return 'ok'


async def clear_queue(request):
    if not await is_authenticated(request):
        return HttpResponse("You must be logged in.")

    user = request.user

    async def delete_queue_element(queue_element):
        await queue_element.adelete()

    async def main(user):
        # Fetch queue elements asynchronously
        queue_elements = await sync_to_async(list)(
            BulkUploadQueueElement.objects.filter(user=user, status='waiting')
        )

        # Create a list of deletion tasks
        tasks = [
            delete_queue_element(queue_element)
            for queue_element in queue_elements
        ]

        # Run all deletion tasks concurrently
        await asyncio.gather(*tasks)

    await main(user)

    return HttpResponse('Queue cleared')


async def upload_frequency_form_change(request):
    if not await is_authenticated(request):
        return HttpResponse("You must be logged in.")

    user = request.user
    upload_status, created = await BulkUploadStatus.objects.aget_or_create(user=user,
                                                                           defaults={'status': 'ok', 'message': ''})

    if request.method == 'GET':
        upload_frequency_form = EtsyUploadFrequencyForm(instance=upload_status)
        return render(request, 'etsy_uploader/etsy_upload_frequency_form.html',
                      {'upload_frequency_form': upload_frequency_form})

    elif request.method == 'POST':
        upload_frequency_form = EtsyUploadFrequencyForm(request.POST, instance=upload_status)
        if upload_frequency_form.is_valid():
            await sync_to_async(upload_frequency_form.save)()
            return render(request, 'etsy_uploader/etsy_upload_frequency_form.html',
                          {'upload_frequency_form': upload_frequency_form})
        else:
            return HttpResponse('Error saving frequency')

    return HttpResponse('Error saving frequency')


async def add_immediately_form_change(request):
    if not await is_authenticated(request):
        return HttpResponse("You must be logged in.")

    user = request.user
    upload_status, created = await BulkUploadStatus.objects.aget_or_create(user=user,
                                                                           defaults={'status': 'ok', 'message': ''})

    if request.method == 'GET':
        add_immediately_form = EtsyUploadAddImmediatelyForm(instance=upload_status)
        return render(request, 'etsy_uploader/add_immediately_form.html',
                      {'add_immediately_form': add_immediately_form})

    elif request.method == 'POST':
        add_immediately_form = EtsyUploadAddImmediatelyForm(request.POST, instance=upload_status)
        if add_immediately_form.is_valid():
            await sync_to_async(add_immediately_form.save)()
            return render(request, 'etsy_uploader/add_immediately_form.html',
                          {'add_immediately_form': add_immediately_form})
        else:
            return HttpResponse('Error saving add_immediately')

    return HttpResponse('Error saving add_immediately')


async def htmx_remove_not_bound_elements(request):
    if request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user = request.user

        designs_urls = await sync_to_async(list)(
            BulkUploadQueueElement.objects.filter(user=user).values_list('designs_urls', flat=True)
        )
        designs_urls_bound_to_queue_element = []
        for designs in designs_urls:
            designs_urls_bound_to_queue_element.extend(designs)

        all_urls_in_paid_storage = await get_urls_from_paid_storage_not_zip(user)  # only urls older than 5 minutes

        print('all_urls_in_paid_storage_older_than_5_min', all_urls_in_paid_storage)
        print('designs_urls_bound_to_queue_element', designs_urls_bound_to_queue_element)

        for url in all_urls_in_paid_storage:
            if url not in designs_urls_bound_to_queue_element:
                print('deleting image from paid storage', url)
                filename = get_filename_from_url(url)
                await remove_from_paid_storage(user, filename)

        return HttpResponse('ok')


async def htmx_queue_info(request):
    if request.method == 'GET':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user = request.user
        processing = await BulkUploadQueueElement.objects.filter(user=user, status='processing').acount()
        queue_elements_count = await BulkUploadQueueElement.objects.filter(user=user).acount()
        queue_elements_count -= processing

        upload_status, created = await BulkUploadStatus.objects.aget_or_create(user=user,
                                                                               defaults={'status': 'ok', 'message': ''})

        # remove queue elements that are processing for more than 10 minutes
        async def delete_if_processing_too_long(queue_element):
            # Check if the element has been processing for more than 10 minutes
            if (now() - queue_element.processing_started_at).total_seconds() > 600:
                print(f'Removed queue element {queue_element.id} due to processing for more than 10 minutes')
                await queue_element.adelete()

        async def remove_processing_queue_elements(user):
            # Fetch the processing queue elements asynchronously
            queue_elements = await sync_to_async(list)(
                BulkUploadQueueElement.objects.filter(user=user, status='processing')
            )

            # Create tasks for deleting elements that have been processing too long
            tasks = [
                delete_if_processing_too_long(queue_element)
                for queue_element in queue_elements
            ]

            # Run all deletion tasks concurrently
            await asyncio.gather(*tasks)

        async def count_elements_in_queue_paid_storage(user):
            # Initialize the AWS S3 parameters
            s3_bucket = settings.AWS_STORAGE_PAID_BUCKET_NAME
            user_id = await get_user_id(user)
            s3_prefix = f"{user_id}/"

            queue_elements_count = 0
            queue_elements_size = 0

            # Get an aiobotocore session
            session = get_session()

            # Create an asynchronous S3 client using aiobotocore session
            async with session.create_client(
                    's3',
                    region_name=settings.AWS_REGION_NAME,
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
            ) as s3_client:
                # Create a paginator
                paginator = s3_client.get_paginator("list_objects_v2")

                # Iterate over pages asynchronously
                async for result in paginator.paginate(Bucket=s3_bucket, Prefix=s3_prefix):
                    # Process each object in the current page
                    for content in result.get("Contents", []):
                        if not content["Key"].endswith(".zip"):
                            queue_elements_count += 1
                            queue_elements_size += content["Size"]

                queue_elements_size = int(queue_elements_size / 1024 / 1024)

            return queue_elements_count, queue_elements_size

        await remove_processing_queue_elements(user)
        await proceed_with_queue(request)
        queue_elements_count_paid_storage, queue_elements_size = await count_elements_in_queue_paid_storage(user)
        cost_per_day = int(queue_elements_size * 2 / 1000)

        return render(request, 'etsy_uploader/queue_info.html',
                      {
                          'queue_elements': queue_elements_count,
                          'processing': processing,
                          'message': upload_status.message,
                          'is_authenticated': True,
                          'app_name': 'etsy_uploader',
                          'queue_elements_paid_storage': queue_elements_count_paid_storage,
                          'queue_elements_size': queue_elements_size,
                          'cost_per_day': cost_per_day,
                      })


async def add_to_queue(request):
    print('bulk_listings_create')
    if request.method == 'POST':
        try:
            if not await is_authenticated(request):
                return HttpResponse("You must be logged in.")

            upload_status, created = await BulkUploadStatus.objects.aget_or_create(user=request.user,
                                                                                   defaults={'status': 'ok',
                                                                                             'message': ''})

            import json
            post_data = json.loads(request.body.decode("utf-8"))
            print('post_data', post_data)

            async def upload_task(user, designs_urls, preset_name, shop_name):
                await BulkUploadQueueElement.objects.acreate(
                    user=user,
                    designs_urls=designs_urls,
                    preset_name=preset_name,
                    shop_name=shop_name
                )

            async def main(post_data, request):
                tasks = [
                    upload_task(
                        request.user,
                        listing_designs_urls,
                        post_data['preset_name'],
                        post_data['shop_name']
                    )
                    for listing_designs_urls in post_data['uploaded_designs_urls']
                ]

                await asyncio.gather(*tasks)

            await main(post_data, request)

            await proceed_with_queue(request)

            return HttpResponse('Added to queue')

        except Exception as e:
            print(e)
            return HttpResponse('Error adding to queue')


async def check_zip(request):
    print('check_zip')
    print(request.POST)
    try:
        zip_url = request.POST.get('zip')
        if not zip_url:
            return HttpResponse('No ZIP URL provided')

        user_id = await get_user_id(request.user)
        res = await aws_invoke_lambda('check-zip2', {'zip_url': zip_url, 'user_id': user_id})

        designs_detected = res['designs_detected']
        listings_to_create = res['listings_to_create']
        uploaded_designs_urls = res['uploaded_designs_urls']

        bulk_upload_status, created = await BulkUploadStatus.objects.aget_or_create(user=request.user,
                                                                                    defaults={'status': 'ok',
                                                                                              'message': ''})
        add_immediately = bulk_upload_status.add_immediately

        credits_cost = ...  # calculate credits cost based on number of listings and current psd_mockups

        return render(request, 'processed_zip.html',
                      {
                          'message': f"""
                          Designs detected: {designs_detected}
                          Listings to create: {listings_to_create}                          
                          """,
                          'id': f'processed-{str(uuid.uuid4())[0:8]}',

                          'is_authenticated': True,
                          'app_name': 'etsy_uploader',
                          'uploaded_designs_urls': uploaded_designs_urls,
                          'add_immediately': add_immediately,
                      })
    except Exception as e:
        print(e)
        return render(request, 'processed_zip.html',
                      {
                          'message': f'Error processing the zip file. {e}',
                          'id': f'processed-{str(uuid.uuid4())[0:8]}',
                          'error': True,
                          'is_authenticated': True,
                          'app_name': 'etsy_uploader',
                      })


async def check_psd(request):
    print('check_psd')
    print(request.POST)

    try:
        psd_url = request.POST.get('psd')
        if not psd_url:
            return HttpResponse('No PSD URL provided')

        res = await aws_invoke_lambda('photopea-result', {"psd_url": psd_url,
                                                          "image_urls": [
                                                              "https://fifdee-static.s3.amazonaws.com/sample.png",
                                                          ],
                                                          "initial": True})

        thumbnail_filename = get_filename_from_url(res['thumbnail_url'])
        image_filename = get_filename_from_url(res['mockup_url'])
        psd_filename = image_filename.replace('.jpg', '')
        layers = res['layers']

        additional_json = {
            'psd': psd_filename,
            'layers': layers,
        }

        psd_type = 'psd'

        try:
            if await is_admin(request):
                psd_for_all = await AdminSetting.objects.aget(name='psd_for_all')
                if psd_for_all.value:
                    print('psd_for_all active: psd_builtin')
                    psd_type = 'psd_builtin'
        except Exception as e:
            ...

        await UploadedImage.objects.acreate(
            user=request.user,
            image_filename=image_filename,
            thumbnail_filename=thumbnail_filename,
            app_name='etsy_uploader',
            type=psd_type,
            additional_json=additional_json
        )

        return render(request, 'processed_psd.html', {
            'result_images': [
                {
                    'output_thumbnail_url': res['thumbnail_url'],
                    'output_image_url': res['mockup_url'],
                    'psd': psd_filename,
                    'layers': layers,
                    'id': f'processed-{str(uuid.uuid4())[0:8]}',
                }
            ],
            'is_authenticated': True,
            'app_name': 'etsy_uploader',
        })

    except Exception as e:
        print(e)
        return render(request, 'processed_psd.html', {
            'result_images': [
                {
                    'message': 'Uploaded file is not supported.',
                    'id': f'processed-{str(uuid.uuid4())[0:8]}',
                }
            ],
            'is_authenticated': True,
            'app_name': 'etsy_uploader',
        })


async def perform_action(request):
    if not await is_authenticated(request):
        return HttpResponse("You must be logged in.")

    print('perform_action')
    user_profile = await get_user_profile(request.user)
    preset_options_instance = await EtsyPreset.objects.aget(user_profile=user_profile,
                                                            name=request.POST.get('preset_name'))

    res = await refresh_token_if_old(await EtsyToken.objects.aget(chosen_in_user_profile=user_profile))
    if 'error' in res:
        return HttpResponse(res['error'])

    images = preset_options_instance.images_urls.split(',')

    preview_images_options = []
    async for e in EtsyPreviewImage.objects.filter(etsy_preset=preset_options_instance):
        preview_images_options.append(await get_model_instance_fields_with_values(e))

    user_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)

    paid_storage = (await EtsyUploaderOptions.objects.aget(user=request.user)).paid_storage

    pinterest_integrated, no_banner = False, False
    try:
        pinterest_token = await PinterestToken.objects.aget(user_profile=user_profile)
    except PinterestToken.DoesNotExist:
        pinterest_token = None

    if pinterest_token:
        if pinterest_token.access_token:
            pinterest_integrated = True
            if pinterest_token.no_banner:
                no_banner = True

    additional_fields = {
        "access_token": user_token.access_token,
        "shop_id": user_token.shop_id,
        "shipping_profile_id": user_token.chosen_shipping_profile,
        "processing_profile_id": user_token.chosen_processing_profile,
        "return_policy": user_token.chosen_return_policy,
        "preview_images_options": preview_images_options,
        "text_result": True,
        "paid_storage": paid_storage,
        "user_id": request.user.id,
        "user_email": await get_user_email(request.user),
        "is_admin": await is_admin(request),
        "pinterest_integrated": pinterest_integrated,
        "no_banner": no_banner,
    }

    psd_mockups = []
    for preview_image_option in preview_images_options:
        if preview_image_option['type'] == 'psd':
            psd_mockups.append(True)

    print('additional_fields', additional_fields)

    usage_cost = await UsageCost.objects.aget(name='etsy_uploader')
    app_cost = usage_cost.cost + 10 * len(psd_mockups)

    if preset_options_instance.upscale:
        upscale_cost_instance = await UsageCost.objects.aget(name='image_upscale')
        app_cost = app_cost + upscale_cost_instance.cost * len(images)
        upscale_model_instance, created = await ImageUpscaleOptions.objects.aget_or_create(user=request.user)
        upscale_model = upscale_model_instance.model
        additional_fields['upscale_model'] = upscale_model

    if preset_options_instance.crop:
        crop_cost_instance = await UsageCost.objects.aget(name='image_crop')
        app_cost = app_cost + crop_cost_instance.cost * len(images)
        crop_model_instance, created = await ImageCropOptions.objects.aget_or_create(user=request.user)
        crop_options = await get_model_instance_fields_with_values(crop_model_instance)
        additional_fields['crop_options'] = crop_options

    if preset_options_instance.no_preview_images:  # 10 credits less
        app_cost = app_cost - 10
        additional_fields['no_preview_images'] = True

    if no_banner and not preset_options_instance.no_preview_images:
        app_cost += 5

    additional_fields['app_cost'] = app_cost

    return await process_authenticated(request, etsy_uploader_process_aws,
                                       preset_options_instance,
                                       images, [], app_cost, 'etsy_uploader', store_uploaded=False,
                                       additional_fields=additional_fields)


async def htmx_storage_form(request):
    print('htmx_storage_form')
    if request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        try:
            storage_options = await EtsyUploaderOptions.objects.aget(user=request.user)
            storage_form = EtsyPaidStorageForm(request.POST, instance=storage_options)

            invalid = False
            if storage_form.is_valid():
                await sync_to_async(storage_form.save)()
            else:
                invalid = True
                print('invalid', storage_form.errors)

            return render(request, f'etsy_uploader/etsy_form_paid_storage.html',
                          {'paid_storage_form': storage_form, 'is_authenticated': True, 'storage_error': invalid})

        except EtsyUploaderOptions.DoesNotExist:
            return HttpResponse('Storage options do not exist')


async def htmx_preset_form(request):
    print('htmx_preset_form')
    if request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        try:
            preset_name = request.POST.get('name', 'generic')
            preset = await EtsyPreset.objects.aget(user_profile=await get_user_profile(request.user), name=preset_name)

            if preset.listing_type == 'digital':
                taxonomy_choices = [
                    ('2078', 'digital prints'),
                    ('6586', 'decorative paper'),
                    ('77', 'digital'),
                    ('6844', 'clip art & image files'),
                ]
                preset_form = EtsyPresetForm(request.POST, instance=preset, taxonomy_choices=taxonomy_choices)
            else:
                taxonomy_dict = dict(EtsyPreset.taxonomy_ids)
                preset_form = EtsyPresetForm(request.POST, instance=preset,
                                             taxonomy_choices=[(preset.taxonomy_id, taxonomy_dict[preset.taxonomy_id])])

            # preset_form = EtsyPresetForm(request.POST, instance=preset)
            details_open = request.POST.get('details_open', None)

            invalid = False
            if preset_form.is_valid():
                fields_to_check = ['title', 'tag1', 'tag2', 'tag3', 'tag4', 'tag5', 'tag6', 'tag7', 'tag8', 'tag9',
                                   'tag10', 'tag11', 'tag12', 'tag13', 'description', 'price']
                for field in fields_to_check:
                    if not preset_form.cleaned_data[field] or preset_form.cleaned_data[field] == '':
                        invalid = True
                        preset_form.add_error(field, 'This field cannot be empty')

                if not invalid:
                    for tag in ['tag1', 'tag2', 'tag3', 'tag4', 'tag5', 'tag6', 'tag7', 'tag8', 'tag9', 'tag10',
                                'tag11', 'tag12', 'tag13']:
                        if preset_form.cleaned_data[tag]:
                            for char in preset_form.cleaned_data[tag]:
                                if not char.isalnum() and char not in ['-', "'", '™', '©', '®'] and char != ' ':
                                    invalid = True
                                    preset_form.add_error(tag,
                                                          "Only alphanumeric characters, spaces, and - ' ™ © ® are allowed")
                if not invalid:
                    tags = [preset_form.cleaned_data[tag] for tag in
                            ['tag1', 'tag2', 'tag3', 'tag4', 'tag5', 'tag6', 'tag7', 'tag8', 'tag9', 'tag10',
                             'tag11', 'tag12', 'tag13']]
                    tags = [tag.lower() for tag in tags if tag]
                    for i in range(len(tags)):
                        for j in range(len(tags)):
                            if i != j and tags[i] == tags[j]:
                                if not invalid:
                                    invalid = True
                                    preset_form.add_error(f'tag{j}', 'Tags must be unique')

                if not invalid:
                    for char in preset_form.cleaned_data['title']:
                        if not char.isalnum() and char not in ['.', '?', ',', ';', '!', ':', '-', "'", '™', '©', '%',
                                                               '&', '[', ']',
                                                               '+', '®'] and char != ' ':
                            invalid = True
                            preset_form.add_error('title', f"Invalid character in title ({char})")

                if not invalid:
                    if preset_form.cleaned_data['title'].count('%') > 1 or preset_form.cleaned_data['title'].count(
                            '&') > 1 or preset_form.cleaned_data['title'].count('+') > 1 or preset_form.cleaned_data[
                        'title'].count(':') > 1:
                        invalid = True
                        preset_form.add_error('title', "Title can contain only one % & + : character")

                if not invalid:
                    print('valid')
                    await sync_to_async(preset_form.save)()

            else:
                invalid = True
                print('invalid', preset_form.errors)

            return render(request, f'etsy_uploader/etsy_form_with_tags.html',
                          {'form': preset_form, 'is_authenticated': True, 'preset_error': invalid,
                           'open': details_open})

        except EtsyPreset.DoesNotExist:
            print('Preset does not exist')
            return HttpResponse('Preset does not exist')

        except Exception as e:
            print(e)
            return HttpResponse('Error saving preset')


async def htmx_variations_form(request):
    print('htmx_variations_form')
    if request.method == "POST":
        preset_name = request.POST.get('preset_name')
        preset = await EtsyPreset.objects.aget(user_profile=await get_user_profile(request.user), name=preset_name)
        selected_variants = preset.variants
        full_variants = variation.get(int(preset.taxonomy_id))

        variations_form = VariationForm(variants=full_variants, selected_variants=selected_variants, data=request.POST)
        if variations_form.is_valid():
            selected_variations = variations_form.cleaned_data

            # Prepare the data to match the preset.variants structure
            updated_variants = []

            for var in full_variants:
                field_name = var['property_name'].replace(' ', '_').lower()
                selected_value_ids = selected_variations.get(field_name)

                # Filter the original value_ids and values based on the selected options
                selected_value_ids_str = ",".join(selected_value_ids)
                selected_values = [
                    value for id, value in zip(var['value_ids'].split(','), var['values'].split(','))
                    if id in selected_value_ids
                ]
                selected_values_str = ",".join(selected_values)

                updated_variant = {
                    'property_name': var['property_name'],
                    'property_id': var['property_id'],
                    'value_ids': selected_value_ids_str,
                    'values': selected_values_str,
                }

                # Add scale_id if it exists in the original variant
                if 'scale_id' in var:
                    updated_variant['scale_id'] = var['scale_id']

                updated_variants.append(updated_variant)

            # Save the updated variants back to the preset
            preset.variants = updated_variants
            await preset.asave()

            # Optionally, redirect or render a success message
            print("Updated variants saved:", updated_variants)

        return render(request, 'etsy_uploader/etsy_form_variations.html', {'variations_form': variations_form})


async def htmx_personalization_form(request):
    print('htmx_personalization_form')
    if request.method == "POST":
        preset_name = request.POST.get('preset_name')
        preset = await EtsyPreset.objects.aget(user_profile=await get_user_profile(request.user), name=preset_name)

        personalization_form = EtsyPersonalizationForm(data=request.POST, instance=preset)
        if personalization_form.is_valid():
            await sync_to_async(personalization_form.save)()
            print('valid')
        else:
            print('invalid', personalization_form.errors)

        return render(request, 'etsy_uploader/etsy_form_personalization.html',
                      {'personalization_form': personalization_form})


async def htmx_bulk_upload_preset_form(request):
    print('htmx_bulk_upload_preset_form')
    if request.method == "GET":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        preset_alias = request.GET.get('alias', '')
        preset_name = request.GET.get('name', 'generic')

        preset_options, just_created = await EtsyPreset.objects.aget_or_create(
            user_profile=await get_user_profile(request.user), name=preset_name,
            defaults=await get_preset_defaults(preset_name))
        if just_created:
            await create_preview_image_defaults(preset_options)

        preset_form, preview_images_forms = await get_preset_form(preset_name, preset_alias,
                                                                  await get_user_profile(request.user),
                                                                  EtsyBulkUploadPresetForm)

        paid_storage_options, created = await EtsyUploaderOptions.objects.aget_or_create(user=request.user)
        paid_storage_form = await sync_to_async(EtsyPaidStorageForm)(instance=paid_storage_options)

        variations_form = None
        if preset_options.variants:
            full_variants = variation.get(int(preset_options.taxonomy_id))
            selected_variants = preset_options.variants
            variations_form = VariationForm(variants=full_variants, selected_variants=selected_variants)

        personalization_form = EtsyPersonalizationForm(instance=preset_options)

        delete_preset = None
        if 'custom' in preset_name:
            delete_preset = preset_name

        return await sync_to_async(render)(request, f'etsy_uploader/etsy_bulk_upload_forms.html',
                                           {
                                               'form': preset_form,
                                               'delete_preset': delete_preset,
                                               'preview_images_forms': preview_images_forms,
                                               'paid_storage_form': paid_storage_form,
                                               'variations_form': variations_form,
                                               'personalization_form': personalization_form,
                                               'listing_type': preset_options.listing_type,
                                               'is_authenticated': True
                                           })

    elif request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        try:
            preset_name = request.POST.get('name', 'generic')
            preset_alias = request.POST.get('alias', '')

            preset = await EtsyPreset.objects.aget(user_profile=await get_user_profile(request.user), name=preset_name)
            if preset_alias != '':
                preset.alias = preset_alias

            if preset.listing_type == 'digital':
                taxonomy_choices = [
                    ('2078', 'digital prints'),
                    ('6586', 'decorative paper'),
                    ('77', 'digital'),
                    ('6844', 'clip art & image files'),
                ]
                preset_form = EtsyBulkUploadPresetForm(request.POST, instance=preset, taxonomy_choices=taxonomy_choices)
            else:
                taxonomy_dict = dict(EtsyPreset.taxonomy_ids)
                preset_form = EtsyBulkUploadPresetForm(request.POST, instance=preset, taxonomy_choices=[
                    (preset.taxonomy_id, taxonomy_dict[preset.taxonomy_id])])
            details_open = request.POST.get('details_open', None)

            invalid = False
            if preset_form.is_valid():
                fields_to_check = ['description', 'price']
                for field in fields_to_check:
                    if not preset_form.cleaned_data[field] or preset_form.cleaned_data[field] == '':
                        invalid = True
                        preset_form.add_error(field, 'This field cannot be empty')

                if not invalid:
                    print('valid')
                    await sync_to_async(preset_form.save)()

            else:
                invalid = True
                print('invalid', preset_form.errors)

            return render(request, f'etsy_uploader/etsy_form_no_tags.html',
                          {'form': preset_form, 'is_authenticated': True, 'preset_error': invalid,
                           'open': details_open})

        except EtsyPreset.DoesNotExist:
            print('Preset does not exist')
            return HttpResponse('Preset does not exist')

        except Exception as e:
            print(e)
            return HttpResponse('Error saving preset')


async def htmx_preview_form(request):
    print('htmx_preview_form')

    if request.method == "POST":
        print(request.POST)
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        try:
            preset_id = request.POST.get('etsy_preset')
            text_open = request.POST.get('text_open', False)
            preset = await EtsyPreset.objects.aget(id=preset_id, user_profile=await get_user_profile(request.user))
            preview_number = request.POST.get('preview_number')
            preview_image = await EtsyPreviewImage.objects.aget(etsy_preset=preset, preview_number=preview_number)
            await refresh_custom_json_links_models([preview_image])

            preview_form = EtsyPreviewImageForm(request.POST, instance=preview_image, auto_id=f'id_{preview_number}_%s')

            def process_form():
                invalid = False
                if preview_form.is_valid():
                    fields_to_check = ['background_transparency']
                    for field in fields_to_check:
                        if preview_form.cleaned_data[field] == '':
                            invalid = True
                            preview_form.add_error(field, 'This field cannot be empty')
                    if preview_form.cleaned_data['background_transparency'] < 0 or \
                            preview_form.cleaned_data['background_transparency'] > 0.9:
                        invalid = True
                        preview_form.add_error('background_transparency', 'This value must be between 0 and 0.9')

                    if preview_form.cleaned_data['type'] == 'custom_image' or preview_form.cleaned_data[
                        'type'] == 'psd':
                        print('custom_json:', preview_form.cleaned_data['custom_json'])
                        if not preview_form.cleaned_data['custom_json'] or preview_form.cleaned_data[
                            'custom_json'] == '[]':
                            invalid = True
                            error_message = 'You must choose at least one image (maximum 20).'
                            if preview_form.cleaned_data['type'] == 'psd':
                                error_message = 'You must choose at least one PSD file (maximum 20).'
                            preview_form.add_error(None, error_message)

                    if not invalid:
                        print('valid')
                        preview_form.save()

                else:
                    invalid = True
                    print('invalid', preview_form.errors)

                return render(request, f'etsy_uploader/etsy_preview_images_form.html',
                              {'preview_form': preview_form, 'is_authenticated': True, 'preview_error': invalid,
                               'open': True, 'text_open': True if text_open.lower() == 'true' else False})

            return await sync_to_async(process_form)()

        except EtsyPreset.DoesNotExist:
            return HttpResponse('Preset does not exist')
        except EtsyPreviewImage.DoesNotExist:
            return HttpResponse('Preview image does not exist')


async def htmx_select_listing_type(request):
    if request.method == 'GET':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
        listing_type_form = await sync_to_async(EtsyListingTypeForm)(initial={'listing_type': token.listing_type})

        return render(request, 'etsy_uploader/etsy_select_listing_type.html',
                      {'listing_type_form': listing_type_form, 'is_authenticated': True})

    elif request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
        listing_type_form = await sync_to_async(EtsyListingTypeForm)(request.POST,
                                                                     initial={'listing_type': token.listing_type})

        if listing_type_form.is_valid():
            token.listing_type = listing_type_form.cleaned_data['listing_type']
            await token.asave()

        return render(request, 'etsy_uploader/etsy_token_reload.html')


async def htmx_select_shipping_profile(request):
    if request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
        shipping_profile_form = await sync_to_async(EtsyShippingProfileForm)(request.POST, initial={
            'chosen': None, 'shipping_profiles': token.shipping_profiles
        })

        if shipping_profile_form.is_valid():
            token.chosen_shipping_profile = shipping_profile_form.cleaned_data['shipping_profile_title']
            await token.asave()

        return render(request, 'etsy_uploader/etsy_shipping_profile.html',
                      {'shipping_profile_form': shipping_profile_form})


async def htmx_select_processing_profile(request):
    if request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)

        # Instantiate the processing profile form with submitted POST data
        processing_profile_form = await sync_to_async(EtsyProcessingProfileForm)(
            request.POST,
            initial={'chosen': None, 'processing_profiles': token.processing_profiles}
        )

        if processing_profile_form.is_valid():
            token.chosen_processing_profile = processing_profile_form.cleaned_data['processing_profile']
            await token.asave()

        return render(
            request,
            'etsy_uploader/etsy_processing_profile.html',
            {'processing_profile_form': processing_profile_form}
        )


async def htmx_select_return_policy(request):
    if request.method == 'POST':
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
        return_policy_form = await sync_to_async(EtsyReturnPolicyForm)(request.POST, initial={
            'chosen': None, 'return_policies': token.return_policies
        })

        if return_policy_form.is_valid():
            token.chosen_return_policy = return_policy_form.cleaned_data['return_policy_title']
            await token.asave()

        return render(request, 'etsy_uploader/etsy_return_policy.html',
                      {'return_policy_form': return_policy_form})


async def htmx_select_shop(request):
    if request.method == "GET":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        try:
            user_profile = await get_user_profile(request.user)
            etsy_tokens = EtsyToken.objects.filter(user_profile=user_profile)
            chosen_shop = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
            chosen_shop_id = chosen_shop.shop_id
            chosen_shop_name = chosen_shop.shop_name

            connected_shops_form = await sync_to_async(ConnectedShopsForm)(
                initial={'shops': etsy_tokens, 'chosen': chosen_shop_id})
            return render(request, "etsy_uploader/etsy_select_shop.html",
                          context={"form": connected_shops_form, "shop_name": chosen_shop_name})
        except EtsyToken.DoesNotExist:
            return HttpResponse('')

    elif request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)
        form = await sync_to_async(ConnectedShopsForm)(request.POST, initial={
            'shops': EtsyToken.objects.filter(user_profile=user_profile), 'chosen': None})
        if form.is_valid():
            etsy_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
            etsy_token.chosen_in_user_profile = None
            await etsy_token.asave()

            etsy_token = await EtsyToken.objects.aget(user_profile=user_profile, shop_id=form.cleaned_data['shop_name'])
            etsy_token.chosen_in_user_profile = user_profile
            await etsy_token.asave()
            return render(request, "etsy_uploader/etsy_token_reload.html")

        return render(request, "etsy_uploader/etsy_token_reload.html")


async def htmx_add_shop(request):
    if request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)

        try:
            current_bound_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
            current_bound_token.chosen_in_user_profile = None
            await current_bound_token.asave()
        except Exception as e:
            print('htmx_add_shop couldnt get current_bound_token', e)

        etsy_token = await EtsyToken.objects.acreate(user_profile=user_profile)
        try:
            user_profile.chosen_etsytoken = etsy_token
            await user_profile.asave()
            await etsy_token.asave()
        except Exception as e:
            print('htmx_add_shop couldnt save etsy_token', e)

        return render(request, "etsy_uploader/etsy_token_reload.html")


async def htmx_remove_shop(request):
    if request.method == "POST":
        if not await is_authenticated(request):
            return HttpResponse("You must be logged in.")

        user_profile = await get_user_profile(request.user)

        try:
            current_bound_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
            current_bound_token.chosen_in_user_profile = None
            await current_bound_token.asave()
            await current_bound_token.adelete()
        except Exception as e:
            print('htmx_remove_shop couldnt get current_bound_token', e)

        if await EtsyToken.objects.filter(user_profile=user_profile).acount() > 0:
            etsy_token = await EtsyToken.objects.filter(user_profile=user_profile).afirst()
            etsy_token.chosen_in_user_profile = user_profile
            await etsy_token.asave()

        return render(request, "etsy_uploader/etsy_token_reload.html")


async def prepare_tags(request):
    if request.method == "POST":
        print('prepare_tags view')
        print('files: ', request.FILES)
        print('post: ', request.POST)

        gc.collect()

        print_memory_allocation('prepare_tags start')
        # preset_alias = request.POST.get('alias', '')
        preset_name = request.POST.get('preset_name')
        title_part = str(request.POST.get('title_part', ''))
        title_part = ''.join(e for e in title_part if e.isalnum() or e == ' ')

        images = await get_images_list_from_post_request(request)
        thumbnails = await get_images_list_from_post_request(request, name='thumbnail')

        if len(images) != len(thumbnails):
            thumbnails = images

        res = await verify_images(images, thumbnails)
        if res.get('processing_error'):
            return render(request, 'processing_error.html', {'processing_error': res.get('processing_error')})

        print_memory_allocation('prepare_tags after verify_images')

        uploaded_urls = []
        uploaded_images = []
        content_thumbnails = []
        uploaded_urls_thumbnails = []
        res = await perform_upload(request.user, 'etsy_uploader', 'user_uploaded', images, thumbnails, uploaded_urls,
                                   uploaded_images, content_thumbnails, uploaded_urls_thumbnails)

        print(uploaded_urls_thumbnails)
        if res.get('processing_error'):
            return render(request, 'processing_error.html', {'processing_error': res.get('processing_error')})

        preset_options, just_created = await EtsyPreset.objects.aget_or_create(
            user_profile=await get_user_profile(request.user), name=preset_name,
            defaults=await get_preset_defaults(preset_name))
        if just_created:
            await create_preview_image_defaults(preset_options)

        result = etsy_uploader_get_description2_aws(
            {
                "input_image_urls": uploaded_urls_thumbnails,
                "resize": False,
                "preset_name": preset_name,
            })

        file_size_info = etsy_uploader_size_check({"input_image_urls": uploaded_urls})

        result = await result

        print('result', result)

        if 'error' in result:
            result = etsy_uploader_get_description2_aws(
                {
                    "input_image_urls": uploaded_urls_thumbnails,
                    "resize": False,
                    "preset_name": preset_name,
                })

            if 'error' in result:
                await file_size_info
                return HttpResponse('Error getting description')

        try:
            description = result['description']
            preset_options.short_description = description
        except KeyError:
            await file_size_info
            return HttpResponse('Error getting description')

        try:
            title_tags = await etsy_uploader_get_tags3_aws(
                {
                    "description": description,
                    "title_part": title_part,
                    "keywords": preset_options.keywords
                })

        except Exception as e:
            print(e)

        file_size_info = await file_size_info
        try:
            file_size_info_message = file_size_info['result']

        except KeyError:
            file_size_info_message = None
            print('file_size_info error:', file_size_info)
            return HttpResponse(
                'Oh no! One of your selected images did not upload successfully and could not be used. Please try again.')

        resize_value = file_size_info.get('resize_value', None)
        print('file_size_info', file_size_info)

        try:
            preset_options.title = title_tags['title']
            for i, tag in enumerate(title_tags['tags']):
                setattr(preset_options, f'tag{i + 1}', tag)

            preset_options.images_urls = ','.join(uploaded_urls)
            preset_options.resize_value = resize_value
            await preset_options.asave()
        except KeyError:
            return HttpResponse('Error getting tags')

        gc.collect()
        print_memory_allocation('prepare_tags end')

        paid_storage_options, created = await EtsyUploaderOptions.objects.aget_or_create(user=request.user)
        paid_storage_form = await sync_to_async(EtsyPaidStorageForm)(instance=paid_storage_options)

        variations_form = None
        if preset_options.variants:
            full_variants = variation.get(int(preset_options.taxonomy_id))
            selected_variants = preset_options.variants
            variations_form = VariationForm(variants=full_variants, selected_variants=selected_variants)

        personalization_form = EtsyPersonalizationForm(instance=preset_options)

        preset_form, preview_images_forms = await get_preset_form(preset_name, preset_options.alias, await get_user_profile(request.user))
        return await sync_to_async(render)(request, "etsy_uploader/etsy_files_info_and_form.html",
                                           {'form': preset_form, 'listing_type': preset_options.listing_type,
                                            'preview_images_forms': preview_images_forms,
                                            'variations_form': variations_form,
                                            'personalization_form': personalization_form,
                                            'file_size_info': file_size_info_message, 'resize_value': resize_value,
                                            'paid_storage_form': paid_storage_form})


async def etsy_uploader(request):
    return await specific_page(request, 'etsy_uploader', 'etsy_uploader')


async def is_already_connected(user_profile, shop_id):
    if await EtsyToken.objects.filter(user_profile=user_profile, shop_id=shop_id).acount() > 1:
        return True

    return False


async def clear_token(etsy_token):
    etsy_token.access_token = ''
    etsy_token.refresh_token = ''
    etsy_token.token_age = now()
    etsy_token.shop_id = uuid.uuid4()
    await etsy_token.asave()


async def clear_session_images(request):
    """
    Concurrently clear all image and thumbnail session items.

    Args:
        request: The request object containing the session
    """
    # Create tasks for clearing images and thumbnails
    tasks = []
    for i in range(50):
        tasks.append(set_session_item(request, f'image{i}', None))
        tasks.append(set_session_item(request, f'thumbnail{i}', None))

    # Run all tasks concurrently
    await asyncio.gather(*tasks)


async def create_default_presets_if_required(user_profile):
    for preset_name in ['generic', 'clipart', 'digital_paper', 'wall_art', 'tumbler_wrap']:
        preset_options, just_created = await EtsyPreset.objects.aget_or_create(
            user_profile=user_profile, name=preset_name,
            defaults=await get_preset_defaults(preset_name))
        if just_created:
            await create_preview_image_defaults(preset_options)


async def etsy_uploader_content(request):
    if request.method == "POST":
        if await is_authenticated(request):
            user_profile = await get_user_profile(request.user)
            try:
                etsy_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)

                if etsy_token.access_token == '':
                    return await etsy_authenticate_link(request)
                else:
                    res = await refresh_token_if_old(etsy_token)
                    if 'error' in res:
                        return HttpResponse(res['error'])

                    response = await ask_for_shop_id(etsy_token)
                    if 'error' in response:
                        return HttpResponse(response['error'])
                    shop_id = response['shop_id']

                    if await is_already_connected(user_profile, shop_id):
                        await clear_token(etsy_token)
                        return render(request, "etsy_uploader/etsy_duplicate_shop.html")

                    shipping_profile_form = None
                    processing_profile_form = None  # 1. Added initializer
                    return_policy_form = None

                    if etsy_token.listing_type == 'physical':
                        # --- SHIPPING PROFILES ---
                        response = await ask_for_shipping_profiles(etsy_token, shop_id)
                        if 'error' in response:
                            return HttpResponse(response['error'])

                        etsy_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
                        if not etsy_token.chosen_shipping_profile:
                            return HttpResponse(
                                'You must have at least one shipping profile in your Etsy shop to create physical product listings. <a href="https://www.etsy.com/your/shops/me/tools/shipping-profiles" target="_blank"><u>Click and create profile.</u></a> Reload this page after setting up the shipping profile.')

                        # --- PROCESSING PROFILES (New) ---
                        response = await ask_for_processing_profiles(etsy_token, shop_id)
                        if 'error' in response:
                            return HttpResponse(response['error'])

                        # Reload token to get the freshly saved processing profile data
                        etsy_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
                        if not etsy_token.chosen_processing_profile:
                            return HttpResponse(
                                'You must have at least one processing profile (handling/processing time) setup on Etsy. <a href="https://www.etsy.com/your/shops/me/tools/shipping-profiles" target="_blank"><u>Click and check your shipping settings.</u></a> Reload this page after updating.')

                        # --- PRODUCTION PARTNERS ---
                        response = await ask_for_production_partners(etsy_token, shop_id)
                        if 'error' in response:
                            return HttpResponse(response['error'])

                        # --- RETURN POLICIES ---
                        return_policies = await get_return_policies(etsy_token, shop_id)
                        etsy_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)

                        return_policy_form = await sync_to_async(EtsyReturnPolicyForm)(
                            initial={'return_policies': etsy_token.return_policies,
                                     'chosen': etsy_token.chosen_return_policy})

                        # --- FORM INSTANTIATIONS ---
                        if etsy_token.chosen_shipping_profile:
                            shipping_profile_form = await sync_to_async(EtsyShippingProfileForm)(
                                initial={'shipping_profiles': etsy_token.shipping_profiles,
                                         'chosen': etsy_token.chosen_shipping_profile})

                        # 2. Build the processing profile form for the frontend dropdown list
                        if etsy_token.chosen_processing_profile:
                            processing_profile_form = await sync_to_async(EtsyProcessingProfileForm)(
                                initial={'processing_profiles': etsy_token.processing_profiles,
                                         'chosen': etsy_token.chosen_processing_profile})

                    bonus_credits = await add_credits_if_new_shop_id(user_profile, shop_id)

                    shop_name = await ask_for_shop_name(etsy_token, shop_id)
                    if 'error' in shop_name:
                        return HttpResponse(shop_name['error'])

                    listing_type = 'physical product' if etsy_token.listing_type == 'physical' else 'digital download'

                    # clear image and thumbnail session data - prepare for newly uploaded
                    await clear_session_images(request)

                    await create_default_presets_if_required(user_profile)

                    try:
                        message = await EtsyUploaderNotice.objects.alast()
                    except EtsyUploaderNotice.DoesNotExist:
                        message = {'content': '', 'type': ''}

                    return render(request, "etsy_uploader/etsy_content.html",
                                  context={"shop_id": shop_id,
                                           "shop_name": shop_name,
                                           "listing_type": listing_type,
                                           "shipping_profile_form": shipping_profile_form,
                                           "return_policy_form": return_policy_form,
                                           "processing_profile_form": processing_profile_form,
                                           "is_authenticated": True,
                                           "message": message,
                                           "is_admin": await is_admin(request),
                                           "bonus_credits": bonus_credits})
            except EtsyToken.DoesNotExist:
                return await etsy_authenticate_link(request)
        else:
            return HttpResponse('You are not authenticated')


async def add_credits_if_new_shop_id(user_profile, shop_id):
    shop, created = await EtsyConnectedShop.objects.aget_or_create(shop_id=shop_id, defaults={'date_connected': now(),
                                                                                              'shop_id': shop_id})
    if created:
        user_profile.credits += 250
        await user_profile.asave()
        return "yes"
    return "no"


async def get_return_policies(etsy_token, shop_id):
    response = await send_request({}, f'https://openapi.etsy.com/v3/application/shops/{shop_id}/policies/return',
                                  etsy_token)
    try:
        return_policies = response['results']
        etsy_token.return_policies = return_policies
        if not etsy_token.chosen_return_policy and return_policies:
            etsy_token.chosen_return_policy = return_policies[0]
        await etsy_token.asave()
        return return_policies
    except KeyError:
        return {'error': 'Error getting return policies.'}


async def ask_for_shipping_profiles(etsy_token, shop_id):
    response = await send_request({}, f'https://openapi.etsy.com/v3/application/shops/{shop_id}/shipping-profiles',
                                  etsy_token)
    try:
        # shipping_profiles = response['results']

        shipping_profiles = [{'shipping_profile_id': profile['shipping_profile_id'], 'title': profile['title']} for
                             profile in response['results']]

        etsy_token.shipping_profiles = shipping_profiles

        if not etsy_token.chosen_shipping_profile and shipping_profiles:
            etsy_token.chosen_shipping_profile = shipping_profiles[0]

        await etsy_token.asave()
        return response
    except KeyError:
        return {'error': 'Error getting shipping_profiles.'}


async def ask_for_processing_profiles(etsy_token, shop_id):
    endpoint = f'https://openapi.etsy.com/v3/application/shops/{shop_id}/readiness-state-definitions?legacy=false'
    response = await send_request({}, endpoint, etsy_token)

    if not response or 'results' not in response:
        return {'error': 'Etsy API failed to return results.'}

    try:
        processing_profiles = []
        for profile in response.get('results', []):
            state_label = profile.get('readiness_state', '').replace('_', ' ').title()

            # Using the keys from your log: 'min_processing_days' and 'max_processing_days'
            min_days = profile.get('min_processing_days', 0)
            max_days = profile.get('max_processing_days', 0)

            # Use the display label Etsy already provides!
            display_label = profile.get('processing_days_display_label', f"{min_days}-{max_days} days")
            title = f"{state_label} ({display_label})"

            processing_profiles.append({
                # Change this to 'processing_profile_id' to satisfy your Form's requirements
                'processing_profile_id': profile.get('readiness_state_id'),
                'title': title
            })

        if processing_profiles:
            etsy_token.processing_profiles = processing_profiles
            if not getattr(etsy_token, 'chosen_processing_profile', None):
                etsy_token.chosen_processing_profile = processing_profiles[0]
            await etsy_token.asave()

        return response
    except Exception as e:
        return {'error': f'Internal Error: {str(e)}'}


async def ask_for_production_partners(etsy_token, shop_id):
    response = await send_request({}, f'https://openapi.etsy.com/v3/application/shops/{shop_id}/production-partners',
                                  etsy_token)
    try:
        production_partners = response['results']
        etsy_token.production_partners = production_partners

        await etsy_token.asave()
        return response
    except KeyError:
        return {'error': 'Error getting production_partners.'}


async def ask_for_shop_id(etsy_token):
    response = await send_request({}, 'https://openapi.etsy.com/v3/application/users/me', etsy_token)
    try:
        print('ask_for_shop_id response', response)
        shop_id = response['shop_id']
        etsy_token.shop_id = shop_id
        await etsy_token.asave()
        return response
    except KeyError:
        return {'error': 'Error getting shop id.'}


async def ask_for_shop_name(etsy_token, shop_id):
    response = await send_request({}, f'https://openapi.etsy.com/v3/application/shops/{shop_id}', etsy_token)
    try:
        shop_name = response['shop_name']
        etsy_token.shop_name = shop_name
        await etsy_token.asave()
        return shop_name

    except KeyError:
        return {'error': 'Error getting shop name.'}


async def refresh_token_if_old(etsy_token):
    if now() - etsy_token.token_age > datetime.timedelta(seconds=etsy_token.expires_in):
        print('Refreshing token')
        async with aiohttp.ClientSession() as session:
            api_url = 'https://api.etsy.com/v3/public/oauth/token'
            data = {
                'grant_type': 'refresh_token',
                'client_id': settings.ETSY_CLIENT_ID,
                'refresh_token': etsy_token.refresh_token,
            }
            async with session.post(api_url, data=data) as resp:
                server_response = await resp.json()
                print(server_response)
                try:
                    etsy_token.access_token = server_response['access_token']
                    etsy_token.refresh_token = server_response['refresh_token']
                    etsy_token.token_age = now()
                    await etsy_token.asave()
                    return {}
                except KeyError:
                    # https://github.com/etsy/open-api/discussions/922
                    try:
                        error_description = server_response['error_description']
                    except KeyError:
                        error_description = ''
                    return {'error': f'The app cannot get access to your Etsy account. '
                                     f'This happens if you manually revoked access to the app via Etsy dashboard or you changed your Etsy password or e-mail address recently. '
                                     f'Click the button above to Remove selected shop and connect it once again. '
                                     f'Your presets settings and paid storage are bound to v45 account and will not be affected.\n '
                                     f'{error_description}'}
    return {}


async def etsy_authenticate_link(request):
    if request.method == "POST":
        code_verifier, code_challenge = pkce.generate_pkce_pair()
        scope = 'listings_w%20shops_r'
        user_profile = await get_user_profile(request.user)
        state = f'{user_profile.id}_upr_{uuid.uuid4()}'

        print(f'state: {state}')
        print(f'user profile id: {user_profile.id}')

        etsy_token, created = await EtsyToken.objects.aget_or_create(user_profile=user_profile,
                                                                     chosen_in_user_profile=user_profile, defaults={
                'user_profile': request.user.userprofile,
                'chosen_in_user_profile': request.user.userprofile,
                'state': state,
                'code_verifier': code_verifier,
                'code_challenge': code_challenge,
            })
        etsy_token.state = state
        etsy_token.code_verifier = code_verifier
        etsy_token.code_challenge = code_challenge
        await etsy_token.asave()

        auth_link = f'https://www.etsy.com/oauth/connect?client_id={settings.ETSY_CLIENT_ID}&response_type=code&redirect_uri={settings.ETSY_REDIRECT_URI}' \
                    f'&scope={scope}&state={state}&code_challenge={code_challenge}&code_challenge_method=S256'

        return render(request, "etsy_uploader/etsy_authenticate.html", context={"auth_link": auth_link})


async def etsy_sends_code(request):
    if request.method == "GET":
        code = request.GET.get('code')
        state = request.GET.get('state')

        # get user profile id from state
        try:
            user_profile_id = state.split('_upr_')[0]
            print(f'user_profile_id in etsy response: {user_profile_id}')
        except Exception as e:
            print(f'no user profile id in state: {e}')

        def set_upr():
            try:
                request.session['upr'] = user_profile_id
            except Exception as e:
                print(f'error setting user profile id: {e}')

        await sync_to_async(set_upr)()

        user_profile = await get_user_profile(request.user)
        if type(user_profile) == str and user_profile == '':
            try:
                user_profile = await UserProfile.objects.aget(id=user_profile_id)
            except Exception as e:
                print(f'error getting user profile: {e}')
                return render(request, "etsy_uploader/etsy_code.html",
                              context={"error": "Error getting user profile. Please try using newer web browser."})

        try:
            etsy_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile, state=state)
            etsy_token.code = code
            await etsy_token.asave()
        except EtsyToken.DoesNotExist:
            return render(request, "etsy_uploader/etsy_code.html", context={"error": "State does not match"})

        return render(request, "etsy_uploader/etsy_code.html")


async def request_token_with_code(request):
    if request.method == 'POST':
        user_profile = await get_user_profile(request.user)
        if type(user_profile) == str and user_profile == '':
            def get_upr():
                return request.session['upr']

            user_profile = await UserProfile.objects.aget(id=await sync_to_async(get_upr)())

        etsy_token = await EtsyToken.objects.aget(chosen_in_user_profile=user_profile)
        data = {
            'grant_type': 'authorization_code',
            'client_id': settings.ETSY_CLIENT_ID,
            'client_secret': settings.ETSY_CLIENT_SECRET,
            'code': etsy_token.code,
            'redirect_uri': settings.ETSY_REDIRECT_URI,
            'code_verifier': etsy_token.code_verifier,
        }

        async with aiohttp.ClientSession() as session:
            api_url = 'https://api.etsy.com/v3/public/oauth/token'
            async with session.post(api_url, data=data) as resp:
                server_response = await resp.json()
                print(server_response)
                try:
                    etsy_token.access_token = server_response['access_token']
                    etsy_token.refresh_token = server_response['refresh_token']
                    etsy_token.code = ''
                    etsy_token.code_verifier = ''
                    etsy_token.code_challenge = ''
                    etsy_token.token_age = now()
                    await etsy_token.asave()
                except KeyError:
                    try:
                        error_description = server_response['error_description']
                        return HttpResponse(f'Error connecting to Etsy ({error_description}). Please try again.')
                    except KeyError:
                        return HttpResponse('Error connecting to Etsy. Please try again.')

        return render(request, "etsy_uploader/etsy_successful_connection.html")


async def is_listing_active(listing_id, user, shop_id):
    user_profile = await get_user_profile(user)
    etsy_token = await EtsyToken.objects.aget(user_profile=user_profile, shop_id=shop_id)
    await refresh_token_if_old(etsy_token)
    etsy_token = await EtsyToken.objects.aget(user_profile=user_profile, shop_id=shop_id)
    response = await send_request({}, f'https://openapi.etsy.com/v3/application/listings/{listing_id}', etsy_token)

    active = response['state'] == 'active'
    return active


async def htmx_get_preview_images(request):
    if request.method == 'POST':
        try:
            thumbnails = await get_images_list_from_post_request(request, name='thumbnail')
            preset_name = request.POST.get('preset_name')
            # api_url = 'https://api.runpod.ai/v2/fqu5i83mwh9y9f/'
            # api_key = settings.RUNPOD_API_SECRET

            preset_options_instance = await EtsyPreset.objects.aget(user_profile=await get_user_profile(request.user),
                                                                    name=preset_name)
            preview_images_options = []
            async for e in EtsyPreviewImage.objects.filter(etsy_preset=preset_options_instance):
                preview_images_options.append(await get_model_instance_fields_with_values(e))

            options = await get_model_instance_fields_with_values(preset_options_instance)

            token = await EtsyToken.objects.aget(chosen_in_user_profile=await get_user_profile(request.user))
            shop_id = token.shop_id

            body_content = {
                "input_image_urls": thumbnails,
                "preview_images_options": preview_images_options,
                "shop_id": shop_id,
                "options": options,
                "small": True
            }

            # result = await send_request_to_runpod(api_url, api_key, body_content, prefix=None,
            #                                       result_keys=['preview_image_urls', 'preview_thumbnail_urls'])

            result = await aws_invoke_lambda("preview-images", body_content)

            preview_image_urls = sorted(result['preview_image_urls'])
            preview_thumbnail_urls = sorted(result['preview_thumbnail_urls'])
            result_images = [
                {
                    'output_thumbnail_url': preview_thumbnail_urls[i],
                    'output_image_url': preview_image_urls[i],
                    'id': f'processed-{str(uuid.uuid4())[0:8]}',
                } for i in range(len(preview_image_urls))
            ]

            return render(request, 'etsy_uploader/etsy_preview_images.html', {'result_images': result_images})
        except Exception as e:
            print(e)
            return render(request, 'etsy_uploader/etsy_preview_images.html',
                          {'error': f'Error getting preview images; {e}'})


async def set_images_from_server_chosen_option(request):
    return await set_images_from_server_chosen_option_generic(request, EtsyUploaderOptions)


async def get_images_from_server_chosen_option(request):
    return await get_images_from_server_chosen_option_generic(request, EtsyUploaderOptions, 'Image Upscale')

@sync_to_async
def get_names(userprofile):
    names = []

    try:
        digital_presets = EtsyPreset.objects.filter(user_profile=userprofile, listing_type='digital')

        for preset in digital_presets:
            if preset.alias == '':
                preset.alias = preset.name
                preset.save()

            names.append(
                {
                    'alias': preset.alias,
                    'name': preset.name,
                }
            )
    except Exception as e:
        print('get_names exception: ', e)

    return names

async def get_user_digital_presets_names_bulk(request):
    if request.method == 'GET':
        userprofile = await get_user_profile(request.user)

        digital_presets_names = sorted(await get_names(userprofile), key=lambda preset: preset['alias'].lower())
        print('custom digital presets names: ', digital_presets_names)

        return render(request, 'etsy_uploader/digital_presets_names_bulk.html',
                      {'digital_presets_names': digital_presets_names})


async def get_user_digital_presets_names(request):
    if request.method == 'GET' or request.method == 'POST':
        userprofile = await get_user_profile(request.user)

        digital_presets_names = sorted(await get_names(userprofile), key=lambda preset: preset['alias'].lower())
        print('custom digital presets names: ', digital_presets_names)

        return render(request, 'etsy_uploader/digital_presets_names.html',
                      {'digital_presets_names': digital_presets_names})


async def bulk_upload_add_new_preset(request):
    if request.method == 'GET':
        userprofile = await get_user_profile(request.user)
        preset_name = f'custom {uuid.uuid4().hex[:8]}'

        try:
            preset_options, just_created = await EtsyPreset.objects.aget_or_create(
                user_profile=userprofile, name=preset_name,
                defaults=await get_preset_defaults(preset_name))
            if just_created:
                await create_preview_image_defaults(preset_options)
                preset_options.alias = request.GET.get('alias', preset_name)
                await preset_options.asave()
        except Exception as e:
            print(f'bulk_upload_add_new_preset exception: {e}')

        return await get_user_digital_presets_names_bulk(request)


async def bulk_upload_remove_preset(request):
    if request.method == 'POST':
        userprofile = await get_user_profile(request.user)
        preset_name = request.POST.get('preset_name')

        try:
            preset = await EtsyPreset.objects.aget(user_profile=userprofile, name=preset_name)
            await preset.adelete()
        except EtsyPreset.DoesNotExist:
            print('could not remove preset - no such preset for given user profile and preset name')

        digital_presets_names = sorted(await get_names(userprofile), key=lambda preset: preset['alias'].lower())
        print('custom digital presets names: ', digital_presets_names)

        return render(request, 'etsy_uploader/digital_presets_names_bulk.html',
                      {'digital_presets_names': digital_presets_names})

async def add_new_preset(request):
    if request.method == 'GET':
        userprofile = await get_user_profile(request.user)
        preset_name = f'custom {uuid.uuid4().hex[:8]}'

        try:
            preset_options, just_created = await EtsyPreset.objects.aget_or_create(
                user_profile=userprofile, name=preset_name,
                defaults=await get_preset_defaults(preset_name))
            if just_created:
                await create_preview_image_defaults(preset_options)
                preset_options.alias = request.GET.get('alias', preset_name)
                await preset_options.asave()
        except Exception as e:
            print(f'add_new_preset exception: {e}')

        return await get_user_digital_presets_names(request)


async def remove_preset(request):
    if request.method == 'POST':
        userprofile = await get_user_profile(request.user)
        preset_name = request.POST.get('preset_name')

        try:
            preset = await EtsyPreset.objects.aget(user_profile=userprofile, name=preset_name)
            await preset.adelete()
        except EtsyPreset.DoesNotExist:
            print('could not remove preset - no such preset for given user profile and preset name')

        digital_presets_names = sorted(await get_names(userprofile), key=lambda preset: preset['alias'].lower())
        print('custom digital presets names: ', digital_presets_names)

        return render(request, 'etsy_uploader/digital_presets_names.html',
                      {'digital_presets_names': digital_presets_names})