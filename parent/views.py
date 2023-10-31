import time

from asgiref.sync import sync_to_async
from django.http import HttpResponse
from django.shortcuts import render

from parent.calls_to_aws import remove_background


# Create your views here.
async def home(request):
    return render(request, 'home.html', {})


async def clicked(request):
    print('Clicked!')
    return HttpResponse('Clicked!')


async def process_submit(request):
    if request.method == 'POST':
        print('Processing submit...')
        result = await remove_background()
        # time.sleep(3)
        print('Done processing submit.')
        return render(request, 'image.html', {'thumbnail': result['thumbnail_url']})
