from django.urls import path

from etsy_uploader.views import etsy_authenticate_link, etsy_sends_code, request_token_with_code, etsy_uploader, \
    etsy_uploader_content, prepare_tags, htmx_preset_form, perform_action, htmx_preview_form, htmx_select_shop, \
    htmx_add_shop, htmx_remove_shop, set_images_from_server_chosen_option, get_images_from_server_chosen_option, \
    htmx_storage_form, check_psd, htmx_bulk_upload_preset_form, check_zip, add_to_queue, htmx_queue_info, clear_queue, \
    resume_queue, htmx_select_listing_type, htmx_select_shipping_profile, htmx_variations_form, \
    htmx_select_return_policy, upload_frequency_form_change, htmx_remove_not_bound_elements, \
    add_immediately_form_change, htmx_personalization_form, htmx_get_preview_images, \
    get_user_digital_presets_names_bulk, \
    bulk_upload_add_new_preset, get_user_digital_presets_names, add_new_preset, bulk_upload_remove_preset, \
    remove_preset, htmx_select_processing_profile
from etsy_uploader.views_paid_storage import delete_file, htmx_show_paid_storage_files, get_paid_storage_info

app_name = 'etsy_uploader'

urlpatterns = [
    path('', etsy_uploader, name='etsy_uploader_home'),
    path('app-content/', etsy_uploader_content, name='etsy_app_content'),
    path('delete-file/<id>/', delete_file, name='delete_file'),
    path('show-paid-storage-files/<index>/', htmx_show_paid_storage_files, name='htmx_show_paid_storage_files'),
    path('select-shop/', htmx_select_shop, name='htmx_select_shop'),
    path('select-shipping-profile/', htmx_select_shipping_profile, name='htmx_select_shipping_profile'),
    path('select-processing-profile/', htmx_select_processing_profile, name='htmx_select_processing_profile'),
    path('select-return-policy/', htmx_select_return_policy, name='htmx_select_return_policy'),
    path('select-listing-type/', htmx_select_listing_type, name='htmx_select_listing_type'),
    path('add-shop/', htmx_add_shop, name='htmx_add_shop'),
    path('remove-shop/', htmx_remove_shop, name='htmx_remove_shop'),
    path('auth', etsy_sends_code, name='etsy_sends_code'),
    path('request-token/', request_token_with_code, name='request_token'),
    path('prepare-tags/', prepare_tags, name='prepare_tags'),
    path('bulk-upload-preset-form/', htmx_bulk_upload_preset_form, name='htmx_bulk_upload_preset_form'),
    path('update-preset-form/', htmx_preset_form, name='htmx_preset_form'),
    path('upload-frequency-form-change/', upload_frequency_form_change, name='upload_frequency_form_change'),
    path('add-immediately-form-change/', add_immediately_form_change, name='add_immediately_form_change'),
    path('update-preview-form/', htmx_preview_form, name='htmx_preview_form'),
    path('update-storage-form/', htmx_storage_form, name='htmx_storage_form'),
    path('remove-not-bound-elements/', htmx_remove_not_bound_elements, name='htmx_remove_not_bound_elements'),
    path('update-variations-form/', htmx_variations_form, name='htmx_variations_form'),
    path('update-personalization-form/', htmx_personalization_form, name='htmx_personalization_form'),
    path('perform-action/', perform_action, name='perform_action'),
    path('check-psd', check_psd, name='check_psd'),
    path('check-zip', check_zip, name='check_zip'),
    path('add-to-queue', add_to_queue, name='add_to_queue'),
    path('queue-info', htmx_queue_info, name='htmx_queue_info'),
    path('clear-queue', clear_queue, name='clear_queue'),
    path('resume-queue', resume_queue, name='resume_queue'),
    path('get-preview-images', htmx_get_preview_images, name='htmx_get_preview_images'),
    path('get-paid-storage-info/', get_paid_storage_info, name='get_paid_storage_info'),
    path('set-images-from-server-chosen-option', set_images_from_server_chosen_option,
         name='set_images_from_server_chosen_option'),
    path('get-images-from-server-chosen-option', get_images_from_server_chosen_option,
         name='get_images_from_server_chosen_option'),
    path('get-user-digital-presets-names-bulk', get_user_digital_presets_names_bulk, name='get_user_digital_presets_names_bulk'),
    path('get-user-digital-presets-names', get_user_digital_presets_names, name='get_user_digital_presets_names'),
    path('bulk-upload-add-new-preset', bulk_upload_add_new_preset, name='bulk_upload_add_new_preset'),
    path('bulk-upload-remove-preset', bulk_upload_remove_preset, name='bulk_upload_remove_preset'),
    path('remove-preset', remove_preset, name='remove_preset'),
    path('add-new-preset', add_new_preset, name='add_new_preset'),
]
