from django.conf import settings

from parent.aws_lambda_generic import send_request_to_aws


# legacy version - not used
async def image_upscale_aws(body_content):
    api_url = 'https://iqdm50474f.execute-api.us-east-1.amazonaws.com/default/ImageUpscale'
    api_key = settings.API_KEY_UPSCALE

    return await send_request_to_aws(api_url, api_key, body_content)
