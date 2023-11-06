import aiohttp as aiohttp
from django.conf import settings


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

