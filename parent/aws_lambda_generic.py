import json

import aiohttp as aiohttp
from asgiref.sync import sync_to_async
from django.conf import settings


@sync_to_async(thread_sensitive=False)
def aws_invoke_lambda(function_name, payload, invocation_type="RequestResponse"):

    client = settings.LAMBDA_CLIENT
    response = client.invoke(
        FunctionName=function_name,
        InvocationType=invocation_type,
        Payload=json.dumps({'body': payload})
    )
    print('response: ', response)

    try:
        return json.loads(json.load(response['Payload'])['body'])
    except Exception as e:
        return None


async def send_request_to_aws(api_url, api_key, body_content):
    print('body content: ', body_content)

    async with aiohttp.ClientSession() as session:
        params = {
            "body": body_content
        }
        async with session.post(api_url,
                                headers={
                                    'x-api-key': api_key,
                                    'content-type': 'application/json',
                                },
                                json=params) as resp:
            server_response = await resp.json()
            return server_response


async def upload_base64(base64_image):
    async with aiohttp.ClientSession() as session:
        api_url = 'https://v7oi37gi3f.execute-api.us-east-1.amazonaws.com/default/base64-to-url'
        api_key = settings.API_KEY_UPLOAD_BASE64
        params = {
            "body": base64_image
        }
        async with session.post(api_url,
                                headers={
                                    'x-api-key': api_key,
                                    'content-type': 'application/json',
                                },
                                json=params) as resp:
            server_response = await resp.json()
            # print(server_response)
            return server_response
