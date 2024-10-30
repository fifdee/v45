"""
URL configuration for v45 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from parent.views import home, reload, robots_txt_view, favicon_view, specific_page, specific_app, privacy_policy, \
    terms_of_use, user_profile, login, signup, reset_password, reload_profile, how_to_make_money, redirection, incompatible_browser
from parent.utility_functions import send_email_confirmation

urlpatterns = [
    path('', home, name='home'),
    path('incompatible-browser/', incompatible_browser, name='incompatible_browser'),
    path('api/', include('v45_api.urls')),
    path('rdr/<name>', redirection, name='redirection'),
    path('rdr/<name>/', redirection, name='redirection'),
    path('reload/', reload, name='reload'),
    path('reload-profile/', reload_profile, name='reload_profile'),
    path('private/admin781603/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('parent/', include('parent.urls')),
    path('robots.txt/', robots_txt_view),
    path('favicon.ico/', favicon_view),
    path('privacy-policy/', privacy_policy, name='privacy_policy'),
    path('how-can-we-earn-money-online-from-home/', how_to_make_money, name='how-can-we-earn-money-online-from-home'),
    path('terms-of-use/', terms_of_use, name='terms_of_use'),
    path('user-profile/', user_profile, name='user_profile'),
    path('user-profile/successfully-added-credits/', user_profile, name='user_profile'),
    path('login/', login, name='login'),
    path('signup/', signup, name='signup'),
    path('reset-password/', reset_password, name='reset_password'),
    path('send-email-confirmation/', send_email_confirmation, name='send_email_confirmation'),
    path('qr/', include('qr.urls')),
    path('background-remover/', include('background_remover.urls')),
    path('logo/', include('logo.urls')),
    path('pinterest/', include('pinterest.urls')),
    path('image-upscale/', include('image_upscale.urls')),
    path('etsy-shop-name-generator/', include('etsy_shop_name_generator.urls')),
    path('pattern-maker/', include('pattern_maker.urls')),
    path('pattern-repeater/', include('pattern_repeater.urls')),
    path('image-generator/', include('image_generator.urls')),
    path('image-crop/', include('image_crop.urls')),
    path('listing-creator-for-etsy/', include('etsy_uploader.urls')),
    path('mailing-admin/', include('mailing_admin.urls')),
    path('etsy-full-automation/', include('etsy_full_automation.urls')),

    path('<template_folder>/<template_name>', specific_page, name='specific_page'),
    path('<template_folder>/<template_name>/', specific_page, name='specific_page'),
    path('<app_name>/', specific_app, name='specific_app'),
]
