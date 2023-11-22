from django.urls import path

from background_remover.views import perform_action

app_name = 'background_remover'

urlpatterns = [
    path('process', perform_action, name='perform_action'),
]
