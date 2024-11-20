from django.urls import path

from qr.views import qr_home, qr_with_code, qr_no_code, htmx_design_form, download_high_res_qr, htmx_show_gallery_items, \
    htmx_search_gallery

app_name = 'qr'

urlpatterns = [
    path('', qr_home, name='qr_home'),
    path('htmx-show-gallery-items/<index>', htmx_show_gallery_items, name='htmx_show_gallery_items'),
    path('htmx/search/', htmx_search_gallery, name='htmx_search_gallery'),
    path('htmx_design_form', htmx_design_form, name='htmx_design_form'),
    path('download-high-res/', download_high_res_qr, name='download_high_res_qr'),
    path('<design_name>/', qr_no_code, name='qr_no_code'),
    path('<design_name>', qr_no_code, name='qr_no_code'),
    path('<design_name>/<code>/', qr_with_code, name='qr_with_code'),
    path('<design_name>/<code>', qr_with_code, name='qr_with_code'),
]
