import base64

from asgiref.sync import sync_to_async
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render
from parent.models import UUID

from parent.aws_lambda_generic import upload_base64
from background_remover.aws_lambda import remove_background
from parent.utility_functions import create_uuid_if_not_exists

BACKGROUND_REMOVER_COST = 5


@sync_to_async
def decrease_credits_of_uuid(uuid):
    with transaction.atomic():
        uuid_model = UUID.objects.select_for_update().get(unique_id=uuid)
        uuid_model.credits -= BACKGROUND_REMOVER_COST
        uuid_model.save()


async def perform_action(request):
    if request.method == 'POST':
        # go on with background removal for specific image
        print('Processing action...')

        uuid = request.POST.get('uuid')
        print(f'uuid: {uuid}')
        if not uuid:
            return render(request, 'please_login.html')
        await create_uuid_if_not_exists(uuid)

        try:
            uuid_model = await UUID.objects.aget(unique_id=uuid)
        except UUID.DoesNotExist:
            return render(request, 'please_login.html')

        if uuid_model.credits < BACKGROUND_REMOVER_COST:
            return render(request, 'please_login.html')

        uploaded = await upload_base64(request.POST.get('image'))
        uploaded_url = uploaded.get('image_url')
        if not uploaded_url:
            uploaded = await upload_base64(request.POST.get('image'))
            uploaded_url = uploaded.get('image_url')
        if not uploaded_url:
            return HttpResponse('Error occurred while uploading image')

        removed = await remove_background(uploaded_url)
        thumbnail_base64 = removed.get('thumbnail_base64')
        if not thumbnail_base64:
            removed = await remove_background(uploaded_url)
            thumbnail_base64 = removed.get('thumbnail_base64')
        if not thumbnail_base64:
            return HttpResponse('Error occurred while processing image')
        thumbnail_base64 = f'data:image/png;base64,{thumbnail_base64}'

        output_image_url = removed.get('output_image_url')

        await decrease_credits_of_uuid(uuid)

        return render(request, 'background_remover/processed_image.html',
                      {
                          'thumbnail_base64': thumbnail_base64,
                          'output_image_url': output_image_url,
                      })

        # logged in? use models to upload image to S3 and get URL, after that invoke AWS remove background API
        # show result after getting response from AWS

        ...

        return HttpResponse(f'<img src="{thumbnail_base64}">')
