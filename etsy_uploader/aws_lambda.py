from threading import Thread

from django.conf import settings
import asyncio

from parent.aws_lambda_generic import send_request_to_aws, aws_invoke_lambda


async def etsy_uploader_process_aws(body_content):
    api_url = 'https://z77yjz5i99.execute-api.us-east-1.amazonaws.com/default/listing-creator'
    api_key = settings.API_KEY_ETSY_UPLOADER

    def f():
        asyncio.run(send_request_to_aws(api_url, api_key, body_content))

    Thread(target=f, daemon=True).start()

    # function_name = 'listing-creator'
    # await aws_invoke_lambda(function_name, body_content, invocation_type="Event")
    return 'Your listing is being created. It may take from 10 seconds up to 2 minutes to appear on Etsy (depending on the size of your images). You may leave this page.'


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
