import base64

from django.http import HttpResponse
from django.shortcuts import render

from parent.aws_lambda_generic import upload_base64
from background_remover.aws_lambda import remove_background


# Create your views here.

async def perform_action(request):
    if request.method == 'POST':
        # go on with background removal for specific image
        print('Processing action...')

        # not logged in? count "free credits" - cache usage based on cookies / IP address
        # block access if limit reached
        # use AWS REST API upload image to S3 and get URL, after that invoke AWS remove background API
        # show result after getting response from AWS

        print(f'uuid: {request.POST.get("uuid")}')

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
        return render(request, 'background_remover/processed_image.html',
                      {
                          'thumbnail_base64': thumbnail_base64,
                          'output_image_url': output_image_url,
                      })

        # logged in? use models to upload image to S3 and get URL, after that invoke AWS remove background API
        # show result after getting response from AWS

        ...

        return HttpResponse(f'<img src="{thumbnail_base64}">')
