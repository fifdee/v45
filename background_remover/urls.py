from django.urls import path

from background_remover.views import select_local_images, perform_action

app_name = 'background_remover'

urlpatterns = [
    path('select', select_local_images, name='select_local_images'),
    path('process', perform_action, name='perform_action'),
]
