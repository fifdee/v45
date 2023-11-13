import base64
import time

import PIL.ImageQt
from asgiref.sync import sync_to_async
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render
from parent.models import UUID

from parent.aws_lambda_generic import upload_base64
from background_remover.aws_lambda import remove_background

BACKGROUND_REMOVER_COST = 5


@sync_to_async
def change_credits_of_uuid(uuid, value=BACKGROUND_REMOVER_COST):
    with transaction.atomic():
        uuid_model = UUID.objects.select_for_update().get(unique_id=uuid)
        uuid_model.credits -= value
        uuid_model.save()


async def perform_action(request):
    if request.method == 'POST':
        from PIL import Image
        from io import BytesIO

        try:
            t1 = time.time()
            input_image = request.POST.get('image')
            img_data = input_image.split(',')[1]
            img_decoded = base64.b64decode(img_data)
            img = Image.open(BytesIO(img_decoded))
            img.verify()
            print(f'Image verified in {time.time() - t1} seconds')
        except Exception as e:
            print(e)
            return HttpResponse('Selected file is broken or not an image')

        uuid = request.POST.get('uuid')
        print(f'uuid: {uuid}')
        if not uuid:
            return render(request, 'please_login.html')

        try:
            uuid_model, created = await UUID.objects.aget_or_create(unique_id=uuid, defaults={'unique_id': uuid})
        except UUID.DoesNotExist:
            return render(request, 'please_login.html')

        if uuid_model.credits < BACKGROUND_REMOVER_COST:
            return render(request, 'please_login.html')

        await change_credits_of_uuid(uuid)

        uploaded = await upload_base64(request.POST.get('image'))
        uploaded_url = uploaded.get('image_url')
        if not uploaded_url:
            uploaded = await upload_base64(request.POST.get('image'))
            uploaded_url = uploaded.get('image_url')
        if not uploaded_url:
            await change_credits_of_uuid(uuid, -BACKGROUND_REMOVER_COST)
            return HttpResponse('Error occurred while uploading image')

        removed = await remove_background(uploaded_url)
        thumbnail_base64 = removed.get('thumbnail_base64')
        if not thumbnail_base64:
            removed = await remove_background(uploaded_url)
            thumbnail_base64 = removed.get('thumbnail_base64')
        if not thumbnail_base64:
            await change_credits_of_uuid(uuid, -BACKGROUND_REMOVER_COST)
            return HttpResponse('Error occurred while processing image')
        thumbnail_base64 = f'data:image/png;base64,{thumbnail_base64}'

        output_image_url = removed.get('output_image_url')

        print('Done processing action')

        return render(request, 'background_remover/processed_image.html',
                      {
                          'thumbnail_base64': thumbnail_base64,
                          'output_image_url': output_image_url,
                      })

        # logged in? use models to upload image to S3 and get URL, after that invoke AWS remove background API
        # show result after getting response from AWS

        ...

        return HttpResponse(f'<img src="{thumbnail_base64}">')
