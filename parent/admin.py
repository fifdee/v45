from django.contrib import admin
from .models import UUID, UserProfile, CreditsPack, UploadedImage, ProcessedImage, UsageCost

admin.site.register(UsageCost)
admin.site.register(UUID)
admin.site.register(UserProfile)
admin.site.register(CreditsPack)
admin.site.register(UploadedImage)
admin.site.register(ProcessedImage)
