from django.contrib import admin
from .models import UUID, User, UserProfile, CreditsPack, UploadedImage, UsageCost, TimeTaken, Redirection, AdminSetting, RunpodResult

class UserProfileAdmin(admin.ModelAdmin):
    search_fields = ['user__username', 'user__email']

class UserAdmin(admin.ModelAdmin):
    search_fields = ['username', 'email']

admin.site.register(User, UserAdmin)
admin.site.register(UsageCost)
admin.site.register(UUID)
admin.site.register(UserProfile, UserProfileAdmin)
admin.site.register(CreditsPack)
admin.site.register(UploadedImage)
admin.site.register(TimeTaken)
admin.site.register(Redirection)
admin.site.register(AdminSetting)
admin.site.register(RunpodResult)