import asyncio
import json

import aiohttp
from asgiref.sync import sync_to_async

from parent.models import RunpodResult
from parent.utility_functions import print_memory_allocation, get_file_size_from_url
from parent.views import generate_private_s3_url, generate_private_s3_url_bucket_key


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


async def send_request_to_runpod(api_url, api_key, body_content, prefix, result_keys=('output_image_url',)):
    print('send_request_to_runpod', body_content)

    result = await send_request_to_runpod_inner(api_url + 'run', api_key, body_content)
    job_id = result['id']
    print('job_id:', job_id)
    time = 0
    response = {}

    s3_bucket = "image-processing-stuff"
    image_subfolder = "processed_images"
    thumbnail_subfolder = "thumbnails"
    if body_content.get("persistent"):
        s3_bucket = "v45"
        image_subfolder = "media"
        thumbnail_subfolder = "media"

    while True:
        print('send_request_to_runpod loop')

        result = await send_request_to_runpod_inner(api_url + 'status/' + job_id, api_key)
        status = result['status']
        if status != 'IN_QUEUE' and status != 'IN_PROGRESS':
            try:
                body = json.loads(result['output']['body'])
                print(body)
                if body.get(result_keys[0]):
                    print('runpod job successful')
                    response = body
                    break
            except Exception as e:
                print(f'Error in runpod job: {e}')
                print(result)
            finally:
                break

        try:
            filename = f'{prefix}_{job_id}.png'
            thumbnailname = f'{prefix}_thumbnail_{job_id}.webp'
            head_file_size = await get_file_size_from_url(f'https://{s3_bucket}.s3.amazonaws.com/{image_subfolder}/{filename}')
            if head_file_size:
                response = {
                    'output_image_url': await generate_private_s3_url_bucket_key(s3_bucket, f'{image_subfolder}/{filename}'),
                    'thumbnail_url': await generate_private_s3_url_bucket_key(s3_bucket, f'{thumbnail_subfolder}/{thumbnailname}'),
                }
                print('runpod job successful - got files from s3')
                break

        except Exception as e:
            print('Tried to get files from s3, but failed:', e)

        await asyncio.sleep(2)
        time += 2

        if time > 120:
            print('runpod job took too long')
            break

    return response
