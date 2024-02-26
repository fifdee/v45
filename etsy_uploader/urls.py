from django.urls import path

from etsy_uploader.views import etsy_authenticate_link, etsy_sends_code, request_token_with_code, etsy_uploader

app_name = 'etsy_uploader'

urlpatterns = [
    path('', etsy_uploader, name='etsy_uploader_home'),
    path('grant-access/', etsy_authenticate_link, name='etsy_authenticate'),
    path('auth/', etsy_sends_code, name='etsy_sends_code'),
    path('request-token/', request_token_with_code, name='request_token'),
]
