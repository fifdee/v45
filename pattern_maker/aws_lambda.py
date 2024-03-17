from django.conf import settings

from parent.aws_lambda_generic import send_request_to_aws, aws_invoke_lambda


async def pattern_maker_aws(body_content):
    api_url = 'https://9o54ck8xu6.execute-api.us-east-1.amazonaws.com/default/pattern-maker'
    api_key = settings.API_KEY_PATTERN_MAKER

    return await send_request_to_aws(api_url, api_key, body_content)

    # function_name = 'pattern-maker'
    # return await aws_invoke_lambda(function_name, body_content)
