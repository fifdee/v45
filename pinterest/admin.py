from django.contrib import admin

from pinterest.models import PinterestToken, PinterestQueueElement

# Register your models here.
admin.site.register(PinterestToken)
admin.site.register(PinterestQueueElement)