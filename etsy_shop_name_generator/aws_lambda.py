from django.conf import settings

from parent.aws_lambda_generic import send_request_to_aws, aws_invoke_lambda


async def etsy_shop_name_generator_aws(body_content):
    api_url = ''
    # api_key = settings.API_KEY_PATTERN_MAKER
    api_key = ''

    return await send_request_to_aws(api_url, api_key, body_content)
