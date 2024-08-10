from django.contrib import admin
from .models import EtsyToken, EtsyPreset, EtsyUploaderOptions, PaidStorageFile, BulkUploadQueueElement

admin.site.register(EtsyToken)
admin.site.register(EtsyPreset)
admin.site.register(EtsyUploaderOptions)
admin.site.register(PaidStorageFile)
admin.site.register(BulkUploadQueueElement)
