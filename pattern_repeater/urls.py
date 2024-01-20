from django.urls import path

from pattern_repeater.views import perform_action, htmx_options_form

app_name = 'pattern_repeater'

urlpatterns = [
    path('process', perform_action, name='perform_action'),
    path('options-form', htmx_options_form, name='htmx_options_form')
]
