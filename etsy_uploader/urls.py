from django.urls import path

from etsy_uploader.views import etsy_authenticate_link, etsy_sends_code, request_token_with_code, etsy_uploader, \
    etsy_uploader_content, prepare_tags, htmx_preset_form, perform_action, htmx_preview_form, htmx_select_shop, \
    htmx_add_shop, htmx_remove_shop, set_images_from_server_chosen_option, get_images_from_server_chosen_option, \
    htmx_storage_form

app_name = 'etsy_uploader'

urlpatterns = [
    path('', etsy_uploader, name='etsy_uploader_home'),
    path('app-content/', etsy_uploader_content, name='etsy_app_content'),
    path('select-shop/', htmx_select_shop, name='htmx_select_shop'),
    path('add-shop/', htmx_add_shop, name='htmx_add_shop'),
    path('remove-shop/', htmx_remove_shop, name='htmx_remove_shop'),
    path('auth', etsy_sends_code, name='etsy_sends_code'),
    path('request-token/', request_token_with_code, name='request_token'),
    path('prepare-tags/', prepare_tags, name='prepare_tags'),
    path('update-preset-form/', htmx_preset_form, name='htmx_preset_form'),
    path('update-preview-form/', htmx_preview_form, name='htmx_preview_form'),
    path('update-storage-form/', htmx_storage_form, name='htmx_storage_form'),
    path('perform-action/', perform_action, name='perform_action'),
    path('set-images-from-server-chosen-option', set_images_from_server_chosen_option,
         name='set_images_from_server_chosen_option'),
    path('get-images-from-server-chosen-option', get_images_from_server_chosen_option,
         name='get_images_from_server_chosen_option')
]
