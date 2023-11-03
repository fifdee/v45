import base64

from django.http import HttpResponse
from django.shortcuts import render

from parent.calls_to_aws import remove_background


# Create your views here.
async def select_local_images(request):
    if request.method == 'POST':
        print('Processing submit...')

        # TODO add form validation here

        print(request.FILES)
        images = request.FILES.getlist('images')

        base_encoded = []

        # from PIL import Image
        for image in images:
            base_encoded.append(base64.b64encode(image.file.read()).decode('utf-8'))
            # image_pil = Image.open(image)
            # print(image_pil.size)
            # image_pil.close()
        base_encoded = ['data:image/png;base64,' + base for base in base_encoded]

        # TODO resize and show smaller images

        # result = await remove_background()
        # print('Done processing submit.')

        return render(request, 'image_selected.html', {
            'images': base_encoded})


async def perform_action(request):
    if request.method == 'POST':
        # go on with background removal for specific image

        return HttpResponse('Done')