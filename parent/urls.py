from django.urls import path

from parent.views import htmx_show_recently_processed_image, htmx_get_current_credits, htmx_clear, htmx_load_template, \
    delete_image, htmx_credits_pack_code, htmx_get_credits_cost

app_name = 'parent'

urlpatterns = [
    path('delete_image/<image_id>', delete_image, name='delete_image'),
    path('get_current_credits', htmx_get_current_credits, name='get_current_credits'),
    path('htmx_credits_pack_code', htmx_credits_pack_code, name='htmx_credits_pack_code'),
    path('htmx_get_credits_cost/<app_name>', htmx_get_credits_cost, name='htmx_get_credits_cost'),
    path('htmx_show_recently_processed_image/<app_name>/<index>', htmx_show_recently_processed_image,
         name='htmx_show_recently_processed_image'),
    path('htmx_clear', htmx_clear, name='clear'),
    path('htmx_load_template/<app_name>/<template_name>', htmx_load_template, name='load_template'),
]
