from qr.models import DesignTemplate, Design, DesignCredits

from django.contrib import admin
from django.contrib import messages
from django.utils.translation import gettext_lazy as _


def duplicate_object(modeladmin, request, queryset):
    for obj in queryset:
        obj.pk = None  # Clear the primary key to create a new instance
        obj.save()

    count = len(queryset)
    messages.success(request, _('Successfully duplicated %(count)d %(items)s.') % {
        'count': count,
        'items': modeladmin.model._meta.verbose_name_plural if count > 1
        else modeladmin.model._meta.verbose_name,
    })


duplicate_object.short_description = _("Duplicate selected items")


# Add to your ModelAdmin class:
class DesignTemplateAdmin(admin.ModelAdmin):
    actions = [duplicate_object]

# Register your models here.
admin.site.register(DesignTemplate, DesignTemplateAdmin)
admin.site.register(Design)
admin.site.register(DesignCredits)