import asyncio
import json

import aiohttp as aiohttp
import botocore
from aiobotocore.session import get_session
from asgiref.sync import sync_to_async
from django.conf import settings


async def aws_invoke_lambda(function_name, payload, invocation_type="RequestResponse"):
    session = get_session()

    # Configure the client with a timeout
    config = botocore.config.Config(
        connect_timeout=1200,
        read_timeout=1200,
        retries={'max_attempts': 0}
    )

    async with session.create_client('lambda', region_name=settings.AWS_REGION_NAME,
                                     aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                                     aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                                     config=config) as client:

        response = await client.invoke(
            FunctionName=function_name,
            InvocationType=invocation_type,
            Payload=json.dumps({'body': payload})
        )

        try:
            response_payload = await response['Payload'].read()  # Read the response payload as bytes
            response_str = response_payload.decode('utf-8')  # Decode the bytes to a string
            response_dict = json.loads(response_str)
            res = json.loads(response_dict['body'])
            return res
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
            return server_response
