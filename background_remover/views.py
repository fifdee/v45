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

        # not logged in? count "free credits" - cache usage based on cookies / IP address
        # block access if limit reached
        # use AWS REST API upload image to S3 and get URL, after that invoke AWS remove background API
        # show result after getting response from AWS

        ...

        # logged in? use models to upload image to S3 and get URL, after that invoke AWS remove background API
        # show result after getting response from AWS

        ...

        return HttpResponse('Done')