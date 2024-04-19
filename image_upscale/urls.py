from django.urls import path

from image_upscale.views import perform_action, htmx_options_form, set_images_from_server_chosen_option, \
    get_images_from_server_chosen_option

app_name = 'image_upscale'

urlpatterns = [
    path('process', perform_action, name='perform_action'),
    path('options-form', htmx_options_form, name='htmx_options_form'),
    path('set-images-from-server-chosen-option', set_images_from_server_chosen_option,
         name='set_images_from_server_chosen_option'),
    path('get-images-from-server-chosen-option', get_images_from_server_chosen_option,
         name='get_images_from_server_chosen_option')
]
