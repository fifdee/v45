import asyncio
import json

import aiohttp

from parent.models import RunpodResult
from parent.utility_functions import print_memory_allocation


# async def send_request_to_runpod(api_url, api_key, body_content):
#     print('options: ', body_content['options'])
#
#     async with aiohttp.ClientSession() as session:
#         params = {
#             "input": body_content
#         }
#         async with session.post(api_url,
#                                 headers={
#                                     'Authorization': api_key,
#                                     'content-type': 'application/json',
#                                 },
#                                 json=params) as resp:
#
#             server_response = await resp.json()
#
#             print_memory_allocation('runpod response')
#
#             return json.loads(server_response['output']['body'])


async def send_request_to_runpod_inner(api_url, api_key, body_content=None):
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

            return server_response


async def send_request_to_runpod(api_url, api_key, body_content):
    result = await send_request_to_runpod_inner(api_url + 'run', api_key, body_content)
    job_id = result['id']
    print('job_id:', job_id)
    response = {}

    while True:
        result = await send_request_to_runpod_inner(api_url + 'status/' + job_id, api_key)
        status = result['status']
        if status != 'IN_QUEUE' and status != 'IN_PROGRESS':
            try:
                body = json.loads(result['output']['body'])
                print(body)
                if body.get('output_image_url'):
                    print('runpod job successful')
                    # response = body
                    break
            except Exception as e:
                print(f'Error in runpod job: {e}')
                print(result)
            finally:
                break

        try:
            response_obj = await RunpodResult.objects.aget(job_id=job_id)
            response = response_obj.response
            print('using runpod response from database')
            await send_request_to_runpod_inner(api_url + 'cancel/' + job_id, api_key)
            break
        except Exception as e:
            ...

        await asyncio.sleep(2)

    return response
