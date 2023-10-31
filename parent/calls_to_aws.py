import aiohttp as aiohttp
from django.conf import settings


async def remove_background():
    async with aiohttp.ClientSession() as session:
        api_url = 'https://zd32lryjnb.execute-api.us-east-1.amazonaws.com/default/alpha'
        api_key = settings.env('API_KEY_REMOVE_BACKGROUND')
        params = {
            "body": {
                "input_image_url": 'https://fifdee-static.s3.amazonaws.com/test_face.png',
            }
        }
        async with session.post(api_url,
                                headers={
                                    'x-api-key': api_key,
                                    'content-type': 'application/json',
                                },
                                json=params) as resp:
            server_response = await resp.json()
            print(server_response)
            return server_response
