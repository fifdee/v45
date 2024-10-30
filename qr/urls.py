from django.urls import path

from qr.views import qr_home, qr_with_code, qr_no_code, htmx_design_form

app_name = 'qr'

urlpatterns = [
    path('', qr_home, name='qr_home'),
    path('htmx_design_form', htmx_design_form, name='htmx_design_form'),
    path('<design_name>/', qr_no_code, name='qr_no_code'),
    path('<design_name>', qr_no_code, name='qr_no_code'),
    path('<design_name>/<code>/', qr_with_code, name='qr_with_code'),
    path('<design_name>/<code>', qr_with_code, name='qr_with_code'),
]
