from django.conf import settings
from parent.runpod_generic import send_request_to_runpod


async def image_upscale_runpod(body_content):
    api_endpoint = 'https://api.runpod.ai/v2/77ohvhrgk377o0/'
    api_secret = settings.RUNPOD_API_SECRET

    return await send_request_to_runpod(api_endpoint, api_secret, body_content, 'upscaled')
