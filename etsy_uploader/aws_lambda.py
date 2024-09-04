from threading import Thread

from django.conf import settings
import asyncio

from image_crop.views import crop_authenticated
from image_upscale.views import upscale_authenticated
from parent.aws_lambda_generic import send_request_to_aws, aws_invoke_lambda


async def etsy_uploader_process_aws(body_content):
    api_url = 'https://z77yjz5i99.execute-api.us-east-1.amazonaws.com/default/listing-creator'
    api_key = settings.API_KEY_ETSY_UPLOADER

    # def f():
    #     asyncio.run(send_request_to_aws(api_url, api_key, body_content))
    #
    # Thread(target=f, daemon=True).start()

    async def upscale_images(images, user_id):
        tasks = [upscale_authenticated([image], user_id) for image in images]
        results = await asyncio.gather(*tasks)
        upscaled = [result[0] for result in results]
        print('upscaled: ', upscaled)

        return upscaled

    async def crop_images(images, user_id):
        tasks = [crop_authenticated([image], user_id) for image in images]
        results = await asyncio.gather(*tasks)

        cropped = []
        for result in results:
            cropped.extend(result)

        return cropped

    async def main():
        try:
            if body_content.get('options'):
                user_id = body_content.get('user_id')

                if body_content['options'].get('upscale'):
                    print('Upscaling images')
                    images = body_content['input_image_urls']
                    if isinstance(images, str):
                        images = images.split(',')
                    body_content['options']['images_urls'] = await upscale_images(images, user_id)
                    body_content['input_image_urls'] = body_content['options']['images_urls']

                if body_content['options'].get('crop'):
                    print('Cropping images')
                    images = body_content['input_image_urls']
                    if isinstance(images, str):
                        images = images.split(',')
                    body_content['options']['images_urls'] = await crop_images(images, user_id)
                    body_content['input_image_urls'] = body_content['options']['images_urls']
        except Exception as e:
            print(f'Error upscaling or cropping images: {e}')
            # NOTIFY USER WITH EMAIL ???

        else:
            print('Sending request to AWS - listing creator')
            await send_request_to_aws(api_url, api_key, body_content)

    def run_main():
        asyncio.run(main())

    Thread(target=run_main, daemon=True).start()

    return 'Your listing is being created. It takes 1-3 minutes to fully appear on Etsy (depending on the size of your images). You may leave this page.'


async def etsy_uploader_get_tags_aws(body_content):
    api_url = 'https://ufx5mc8yp0.execute-api.us-east-1.amazonaws.com/default/captioning'
    api_key = settings.API_KEY_GET_TAGS

    return await send_request_to_aws(api_url, api_key, body_content)


async def etsy_uploader_get_tags_v2_aws(body_content):
    api_url = 'https://asy6lqssk0.execute-api.us-east-1.amazonaws.com/default/tags-v2'
    api_key = settings.API_KEY_GET_TAGS_V2

    return await send_request_to_aws(api_url, api_key, body_content)


async def etsy_uploader_get_description_aws(body_content):
    api_url = 'https://sm0nn94ktl.execute-api.us-east-1.amazonaws.com/default/description'
    api_key = settings.API_KEY_GET_DESCRIPTION

    return await send_request_to_aws(api_url, api_key, body_content)


async def etsy_uploader_size_check(body_content):
    api_url = 'https://anse70ar41.execute-api.us-east-1.amazonaws.com/default/size-check'
    api_key = settings.API_KEY_SIZE_CHECK

    return await send_request_to_aws(api_url, api_key, body_content)
