from django.urls import path

from image_generator.views import perform_action, htmx_options_form

app_name = 'image_generator'

urlpatterns = [
    path('process', perform_action, name='perform_action'),
    path('options-form', htmx_options_form, name='htmx_options_form')
]
