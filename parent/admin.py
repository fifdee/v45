from django.contrib import admin
from django.contrib.auth import login
from django.http import HttpResponseRedirect

from .models import UUID, User, UserProfile, CreditsPack, UploadedImage, UsageCost, TimeTaken, Redirection, AdminSetting, RunpodResult

class UserProfileAdmin(admin.ModelAdmin):
    search_fields = ['user__username', 'user__email']


@admin.action(description='Log in as selected user')
def login_as_user(modeladmin, request, queryset):
    if queryset.count() != 1:
        modeladmin.message_user(request, "Please select exactly one user to impersonate.", level='ERROR')
        return

    target_user = queryset.first()

    # You must explicitly define the backend when bypassing standard auth,
    # otherwise Django's login() will throw an error.
    backend = 'django.contrib.auth.backends.ModelBackend'

    # Log the admin out of their current session and into the target user's session
    login(request, target_user, backend=backend)

    # Redirect to your SaaS dashboard URL name
    return HttpResponseRedirect('/')

class UserAdmin(admin.ModelAdmin):
    actions = [login_as_user]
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