from django.contrib import admin
from .models import EtsyToken, EtsyPreset, EtsyUploaderOptions

admin.site.register(EtsyToken)
admin.site.register(EtsyPreset)
admin.site.register(EtsyUploaderOptions)
