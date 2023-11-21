from django.urls import path

from background_remover.views import perform_action, htmx_get_current_credits

app_name = 'background_remover'

urlpatterns = [
    path('process', perform_action, name='perform_action'),
    path('get_current_credits', htmx_get_current_credits, name='get_current_credits'),
]
