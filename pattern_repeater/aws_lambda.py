from django.conf import settings

from parent.aws_lambda_generic import send_request_to_aws


async def pattern_repeater_aws(body_content):
    api_url = 'https://hi2eixqy1h.execute-api.us-east-1.amazonaws.com/default/pattern-repeater'
    api_key = settings.API_KEY_PATTERN_REPEATER

    return await send_request_to_aws(api_url, api_key, body_content)
