from threading import Thread

from django.conf import settings
import asyncio

from parent.aws_lambda_generic import send_request_to_aws, aws_invoke_lambda


async def etsy_uploader_process_aws(body_content):
    # api_url = 'https://z77yjz5i99.execute-api.us-east-1.amazonaws.com/default/listing-creator'
    # api_url = 'https://5pwxdismf5.execute-api.us-east-1.amazonaws.com/default/listing-creator2'
    api_url = 'https://8hrh7gazjf.execute-api.us-east-1.amazonaws.com/default/listing-creator3'
    # api_key = settings.API_KEY_ETSY_UPLOADER
    # api_key = settings.API_KEY_ETSY_UPLOADER2
    api_key = settings.API_KEY_ETSY_UPLOADER3

    def f():
        asyncio.run(send_request_to_aws(api_url, api_key, body_content))

    Thread(target=f, daemon=True).start()

    return 'Your listing is being created. It takes 1-3 minutes to fully appear on Etsy (depending on the size and number of your images). You may leave this page.'


async def etsy_uploader_get_tags_aws(body_content):
    api_url = 'https://ufx5mc8yp0.execute-api.us-east-1.amazonaws.com/default/captioning'
    api_key = settings.API_KEY_GET_TAGS

    return await send_request_to_aws(api_url, api_key, body_content)


async def etsy_uploader_get_tags_v2_aws(body_content):
    api_url = 'https://asy6lqssk0.execute-api.us-east-1.amazonaws.com/default/tags-v2'
    api_key = settings.API_KEY_GET_TAGS_V2

    return await send_request_to_aws(api_url, api_key, body_content)

async def etsy_uploader_get_tags3_aws(body_content):
    api_url = 'https://8v7yx442bh.execute-api.us-east-1.amazonaws.com/default/tags3'
    api_key = settings.API_KEY_GET_TAGS3

    return await send_request_to_aws(api_url, api_key, body_content)


async def etsy_uploader_get_description_aws(body_content):
    api_url = 'https://sm0nn94ktl.execute-api.us-east-1.amazonaws.com/default/description'
    api_key = settings.API_KEY_GET_DESCRIPTION

    return await send_request_to_aws(api_url, api_key, body_content)


async def etsy_uploader_get_description2_aws(body_content):
    api_url = 'https://au3lp98aac.execute-api.us-east-1.amazonaws.com/default/description2'
    api_key = settings.API_KEY_GET_DESCRIPTION2

    return await send_request_to_aws(api_url, api_key, body_content)


async def etsy_uploader_size_check(body_content):
    api_url = 'https://anse70ar41.execute-api.us-east-1.amazonaws.com/default/size-check'
    api_key = settings.API_KEY_SIZE_CHECK

    return await send_request_to_aws(api_url, api_key, body_content)
