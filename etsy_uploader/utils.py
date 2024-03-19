import base64
import random

import aiohttp
from asgiref.sync import sync_to_async
from django.conf import settings
from itertools import combinations
from django.templatetags.static import static

from etsy_uploader.etsy_preset_defaults import get_preset_defaults, create_preview_image_defaults
from etsy_uploader.forms import EtsyPresetForm, EtsyPreviewImageForm
from etsy_uploader.models import EtsyPreset, EtsyPreviewImage


@sync_to_async
def get_preview_forms(preview_image_instances):
    return [EtsyPreviewImageForm(instance=instance) for instance in preview_image_instances.order_by('preview_number')]


async def get_preset_form(preset_name, user_profile):
    preset, just_created = await EtsyPreset.objects.aget_or_create(user_profile=user_profile, name=preset_name,
                                                                   defaults=await get_preset_defaults(preset_name))

    if just_created:
        await create_preview_image_defaults(preset)

    preset_form = EtsyPresetForm(instance=preset)
    preview_image_instances = EtsyPreviewImage.objects.filter(etsy_preset=preset)
    preview_image_forms = await get_preview_forms(preview_image_instances)

    return preset_form, preview_image_forms


async def send_request(data, endpoint, token, method='GET', content_type='application/x-www-form-urlencoded',
                       files=None):
    headers = {
        'Content-Type': content_type,
        'x-api-key': settings.ETSY_CLIENT_ID,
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
