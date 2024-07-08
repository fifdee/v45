from django.urls import path

from etsy_full_automation.views import etsy_full_automation_content, discard, proceed

app_name = 'etsy_full_automation'

urlpatterns = [
    path('app-content/', etsy_full_automation_content, name='etsy_full_automation_content'),
    path('discard/', discard, name='discard'),
    path('proceed/', proceed, name='proceed'),
]
