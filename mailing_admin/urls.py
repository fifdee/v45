from django.urls import path

from mailing_admin.views import show, send

app_name = 'mailing_admin'

urlpatterns = [
    path('show/', show, name='show'),
    path('send/', send, name='send'),
]
