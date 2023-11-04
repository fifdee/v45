import base64

from django.http import HttpResponse
from django.shortcuts import render

from parent.calls_to_aws import remove_background


# Create your views here.

async def perform_action(request):
    if request.method == 'POST':
        # go on with background removal for specific image
        print('Processing action...')
        # print(request.FILES)
        # print(request.POST)
        return HttpResponse('Done')