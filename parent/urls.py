from django.urls import path

from parent.views import htmx_show_recently_uploaded_or_processed_images, htmx_get_current_credits, htmx_clear, \
    htmx_load_template, \
    delete_image, htmx_credits_pack_code, htmx_get_credits_cost, htmx_get_time_taken, get_presigned_url_for_upload, \
    get_results_from_svgrepo, show_svg_search_form
from parent.views_processing import perform_upload_only_generic

app_name = 'parent'

urlpatterns = [
    path('delete-image/<image_id>', delete_image, name='delete_image'),
    path('get-current-credits', htmx_get_current_credits, name='get_current_credits'),
    path('htmx-credits-pack-code', htmx_credits_pack_code, name='htmx_credits_pack_code'),
    path('htmx-get-credits-cost/<app_name>', htmx_get_credits_cost, name='htmx_get_credits_cost'),
    path('htmx-show-recently-uploaded-or-processed-images/<app_name>/<type>/<index>',
         htmx_show_recently_uploaded_or_processed_images,
         name='htmx_show_recently_uploaded_or_processed_images'),
    path('htmx-clear', htmx_clear, name='clear'),
    path('htmx-load-template/<app_name>/<template_name>', htmx_load_template, name='load_template'),
    path('htmx-get-time-taken/<app_name>', htmx_get_time_taken, name='get_time_taken'),
    path('upload-only/<app_name>/<type>/', perform_upload_only_generic, name='perform_upload_only'),
    path('get-presigned-url-for-upload/', get_presigned_url_for_upload, name='get_presigned_url_for_upload'),
    path('show-svg-search-form/', show_svg_search_form, name='show_svg_search_form'),
    path('get-results-from-svgrepo/', get_results_from_svgrepo, name='get_results_from_svgrepo'),
]
