import base64
import datetime
import random
import re

import aiohttp
from aiobotocore.session import get_session
from asgiref.sync import sync_to_async
from dateutil import tz
from django.conf import settings
from itertools import combinations
from django.templatetags.static import static

from etsy_uploader.etsy_preset_defaults import get_preset_defaults, create_preview_image_defaults
from etsy_uploader.forms import EtsyPresetForm, EtsyPreviewImageForm
from etsy_uploader.models import EtsyPreset, EtsyPreviewImage
from parent.utility_functions import get_filename_from_url
from parent.views import generate_private_s3_url, get_user_id


async def remove_from_paid_storage(user, filename):
    s3_bucket = settings.AWS_STORAGE_PAID_BUCKET_NAME
    user_id = await get_user_id(user)
    s3_key = f"{user_id}/{filename}"

    # Get an aiobotocore session
    session = get_session()

    # Create an asynchronous S3 client using aiobotocore session
    async with session.create_client(
            's3',
            region_name=settings.AWS_REGION_NAME,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
    ) as s3_client:
        # Delete the object
        await s3_client.delete_object(Bucket=s3_bucket, Key=s3_key)


# async def get_urls_from_paid_storage_not_zip(user):
#     s3_bucket = settings.AWS_STORAGE_PAID_BUCKET_NAME
#     user_id = await get_user_id(user)
#     s3_prefix = f"{user_id}/"
#
#     # Get an aiobotocore session
#     session = get_session()
#
#     filenames = []
#
#     # Create an asynchronous S3 client using aiobotocore session
#     async with session.create_client(
#             's3',
#             region_name=settings.AWS_REGION_NAME,
#             aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
#             aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
#     ) as s3_client:
#         # Create a paginator
#         paginator = s3_client.get_paginator("list_objects_v2")
#
#         # Iterate over pages asynchronously
#         async for result in paginator.paginate(Bucket=s3_bucket, Prefix=s3_prefix):
#             # Process each object in the current page
#             for content in result.get("Contents", []):
#                 if not content["Key"].endswith(".zip"):
#                     filenames.append(content["Key"])
#
#     urls = [f'https://{s3_bucket}.s3.amazonaws.com/{filename}' for filename in filenames]
#
#     return urls


async def get_urls_from_paid_storage_not_zip(user):
    s3_bucket = settings.AWS_STORAGE_PAID_BUCKET_NAME
    user_id = await get_user_id(user)
    s3_prefix = f"{user_id}/"

    # Get an aiobotocore session
    session = get_session()

    filenames = []
    now = datetime.datetime.now(tz.UTC)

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
                    # Check if the object is older than 5 minutes
                    last_modified = content["LastModified"]
                    age = now - last_modified
                    if age.total_seconds() > 300:  # 5 minutes in seconds
                        filenames.append(content["Key"])

    urls = [f'https://{s3_bucket}.s3.amazonaws.com/{filename}' for filename in filenames]

    return urls


@sync_to_async
def refresh_custom_json_links(preview_image_forms):
    for form in preview_image_forms:
        if form.instance.type == 'custom_image' or form.instance.type == 'psd':
            custom_json = form.instance.custom_json
            if custom_json:
                for el in custom_json:
                    for key in el.keys():
                        url = el[key]
                        if url.startswith('http'):
                            filename = get_filename_from_url(url)
                            el[key] = generate_private_s3_url(filename, True)
                            print('el[key]', el[key])


@sync_to_async
def refresh_custom_json_links_models(preview_image_models):
    for model in preview_image_models:
        if model.type == 'custom_image' or model.type == 'psd':
            custom_json = model.custom_json
            if custom_json:
                for el in custom_json:
                    for key in el.keys():
                        url = el[key]
                        if url.startswith('http'):
                            filename = get_filename_from_url(url)
                            el[key] = generate_private_s3_url(filename, True)
                            print('el[key]', el[key])
            model.save()


@sync_to_async
def get_preview_forms(preview_image_instances):
    return [EtsyPreviewImageForm(instance=instance, auto_id=f'id_{instance.preview_number}_%s') for instance in
            preview_image_instances.order_by('preview_number')]


async def get_preset_form(preset_name, preset_alias, user_profile, EtsyPresetFormModel=EtsyPresetForm):
    preset, just_created = await EtsyPreset.objects.aget_or_create(user_profile=user_profile, name=preset_name,
                                                                   defaults=await get_preset_defaults(preset_name))

    if preset_alias == '':
        preset.alias = preset_name
        await preset.asave()
    else:
        if preset.alias != preset_alias:
            preset.alias = preset_alias
            await preset.asave()

    if just_created:
        await create_preview_image_defaults(preset)

    taxonomy_choices = [
        ('2078', 'digital prints'),
        ('6586', 'decorative paper'),
        ('77', 'digital'),
        ('6844', 'clip art & image files'),
    ]

    if preset.listing_type == 'digital':
        preset_form = EtsyPresetFormModel(instance=preset, taxonomy_choices=taxonomy_choices)
    else:
        taxonomy_dict = dict(EtsyPreset.taxonomy_ids)
        preset_form = EtsyPresetFormModel(instance=preset, taxonomy_choices=[(preset.taxonomy_id, taxonomy_dict[preset.taxonomy_id])])
    preview_image_instances = EtsyPreviewImage.objects.filter(etsy_preset=preset)
    await refresh_custom_json_links_models(preview_image_instances)

    preview_image_forms = await get_preview_forms(preview_image_instances)

    if len(preview_image_forms) == 0:
        print('No preview images found for preset, recreating defaults')
        await create_preview_image_defaults(preset)
        preview_image_instances = EtsyPreviewImage.objects.filter(etsy_preset=preset)
        preview_image_forms = await get_preview_forms(preview_image_instances)

    return preset_form, preview_image_forms


async def send_request(data, endpoint, token, method='GET', content_type='application/x-www-form-urlencoded',
                       files=None):
    headers = {
        'Content-Type': content_type,
        'x-api-key': f'{settings.ETSY_CLIENT_ID}:{settings.ETSY_CLIENT_SECRET}',
        'Authorization': f'Bearer {token.access_token}'
    }

    async with aiohttp.ClientSession() as session:
        if method == 'GET':
            async with session.get(endpoint, headers=headers) as resp:
                server_response = await resp.json()
                return server_response
        elif method == 'POST':
            async with session.post(endpoint, headers=headers, data=data, files=files) as resp:
                server_response = await resp.json()
                return server_response


def get_delay_in_hours(upload_frequency):
    # Pattern to capture numbers (including fractions) and units
    pattern = re.search(r'(\d+(?:_\d+)?)(?:_(hour|minutes))', upload_frequency)

    # Extracting the number and unit from the match
    if pattern:
        # Replace underscores with a dot to handle fractional values correctly
        delay_str = pattern.group(1).replace('_', '.')
        delay = float(delay_str)  # Convert to float for fractional values
        unit = pattern.group(2)

        # Convert the delay to hours if needed
        if unit == 'hour':
            delay_in_hours = delay
        elif unit == 'minutes':
            delay_in_hours = delay / 60
        else:
            delay_in_hours = None

        return delay_in_hours
    else:
        print("Invalid format")
        return None
