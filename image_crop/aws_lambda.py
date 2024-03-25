from django.conf import settings

from parent.aws_lambda_generic import send_request_to_aws


async def image_crop_aws(body_content):
    api_url = 'https://vsyv4tw0w0.execute-api.us-east-1.amazonaws.com/default/crop'
    api_key = settings.API_KEY_IMAGE_CROP

    return await send_request_to_aws(api_url, api_key, body_content)
