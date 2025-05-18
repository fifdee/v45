from django.contrib import admin
from .models import EtsyToken, EtsyPreset, EtsyUploaderOptions, PaidStorageFile, BulkUploadQueueElement, \
    BulkUploadError, BulkUploadStatus, EtsyPreviewImage, EtsyUploaderNotice

class EtsyPreviewImageAdmin(admin.ModelAdmin):
    search_fields = ['etsy_preset__name', 'etsy_preset__user_profile__user__email']

class EtsyPresetAdmin(admin.ModelAdmin):
    search_fields = ['user_profile__user__email', 'user_profile__user__username', 'name']

class EtsyStatusAdmin(admin.ModelAdmin):
    search_fields = ['user_profile__user__email', 'user_profile__user__username']

class EtsyTokenAdmin(admin.ModelAdmin):
    search_fields = ['user_profile__user__email', 'user_profile__user__username', 'shop_id', 'shop_name']

class PaidStorageFileAdmin(admin.ModelAdmin):
    search_fields = ['user__email', 'user__username', 'filename']

admin.site.register(EtsyToken, EtsyTokenAdmin)
admin.site.register(EtsyPreset, EtsyPresetAdmin)
admin.site.register(EtsyPreviewImage, EtsyPreviewImageAdmin)
admin.site.register(EtsyUploaderOptions)
admin.site.register(PaidStorageFile, PaidStorageFileAdmin)
admin.site.register(BulkUploadQueueElement)
admin.site.register(BulkUploadError)
admin.site.register(BulkUploadStatus, EtsyStatusAdmin)
admin.site.register(EtsyUploaderNotice)
