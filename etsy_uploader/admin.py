from django.contrib import admin
from .models import EtsyToken, EtsyPreset, EtsyUploaderOptions, PaidStorageFile, BulkUploadQueueElement, \
    BulkUploadError, BulkUploadStatus, EtsyPreviewImage

admin.site.register(EtsyToken)
admin.site.register(EtsyPreset)
admin.site.register(EtsyPreviewImage)
admin.site.register(EtsyUploaderOptions)
admin.site.register(PaidStorageFile)
admin.site.register(BulkUploadQueueElement)
admin.site.register(BulkUploadError)
admin.site.register(BulkUploadStatus)
