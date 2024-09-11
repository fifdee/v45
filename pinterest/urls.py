from django.urls import path

from pinterest.views import pinterest_sends_code, request_token_with_code, pinterest_content, htmx_remove_pinterest, \
    htmx_select_board, htmx_no_banner

app_name = 'pinterest'

urlpatterns = [
    path('auth', pinterest_sends_code, name='pinterest_sends_code'),
    path('request-token/', request_token_with_code, name='request_token'),
    path('app-content/', pinterest_content, name='pinterest_app_content'),
    path('remove-pinterest/', htmx_remove_pinterest, name='htmx_remove_pinterest'),
    path('select-board/', htmx_select_board, name='htmx_select_board'),
    path('no-banner/', htmx_no_banner, name='htmx_no_banner'),
]
