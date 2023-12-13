from django.contrib import admin
from .models import UUID, User, UserProfile, CreditsPack, UploadedImage, UsageCost

admin.site.register(User)
admin.site.register(UsageCost)
admin.site.register(UUID)
admin.site.register(UserProfile)
admin.site.register(CreditsPack)
admin.site.register(UploadedImage)
