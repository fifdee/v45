from django.contrib import admin

from etsy_shop_name_generator.models import EtsyShopNameGeneratorOptions, EtsyShopPhrase, EtsyShopName, CheckShopNameQueue

# Register your models here.
admin.site.register(EtsyShopNameGeneratorOptions)
admin.site.register(EtsyShopPhrase)
admin.site.register(EtsyShopName)
admin.site.register(CheckShopNameQueue)