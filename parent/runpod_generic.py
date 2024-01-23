import json

import aiohttp


async def send_request_to_runpod(api_url, api_key, body_content):
    print('options: ', body_content['options'])

    async with aiohttp.ClientSession() as session:
        params = {
            "input": body_content
        }
        async with session.post(api_url,
                                headers={
                                    'Authorization': api_key,
                                    'content-type': 'application/json',
                                },
                                json=params) as resp:

            server_response = await resp.json()

            print(server_response)
            return json.loads(server_response['output']['body'])
