import aiohttp as aiohttp
from django.conf import settings


async def remove_background_aws(body_content):
    print('options: ', body_content['options'])

    async with aiohttp.ClientSession() as session:
        if body_content['options']['method'] == 'u2net':
            api_url = 'https://zd32lryjnb.execute-api.us-east-1.amazonaws.com/default/alpha'
            api_key = settings.API_KEY_REMOVE_BACKGROUND
        elif body_content['options']['method'] == 'isnet':
            api_url = 'https://nkrq4nnsv1.execute-api.us-east-1.amazonaws.com/default/rembg-from-image'
            api_key = settings.API_KEY_REMOVE_BACKGROUND_ISNET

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
            # print(server_response)
            return server_response
