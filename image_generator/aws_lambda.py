from django.conf import settings

from parent.aws_lambda_generic import send_request_to_aws, aws_invoke_lambda


async def freepik_gen_aws(body_content):
    api_url = 'https://4dj5n06qvj.execute-api.us-east-1.amazonaws.com/default/freepikgen'
    api_key = settings.FREEPIKGEN_API_KEY

    return await send_request_to_aws(api_url, api_key, body_content)