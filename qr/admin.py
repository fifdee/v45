from django.contrib import admin

from qr.models import DesignTemplate, Design, DesignCredits

# Register your models here.
admin.site.register(DesignTemplate)
admin.site.register(Design)
admin.site.register(DesignCredits)