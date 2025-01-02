import os
import uuid
from tempfile import NamedTemporaryFile
from urllib import request
from urllib.request import urlopen

from asgiref.sync import sync_to_async
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.files import File
from django.db import models
from django.db.models.signals import post_save

from parent.utility_functions import delete_from_aws


# Create your models here.
class User(AbstractUser):
    pass

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        try:
            if self.userprofile:
                pass
        except UserProfile.DoesNotExist:
            UserProfile.objects.create(user=self)

    def __str__(self):
        return self.username + ' - ' + self.email + ' - ' + str(self.userprofile.credits)


class UsageCost(models.Model):
    name = models.CharField(max_length=255)
    cost = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.name} - {self.cost} credits'


class UUID(models.Model):
    unique_id = models.CharField(max_length=255, unique=True)
    user = models.ManyToManyField(User)  # in case JS generated UUID is not unique (unlikely)
    credits = models.IntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.unique_id} - {self.credits} credits'


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    credits = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.user.username} - {self.credits} credits - {self.user.email}'


class CreditsPack(models.Model):  # create automatically via API call (Etsy / Gumroad sale)
    credits_amount = models.IntegerField()
    buyer_email = models.EmailField(null=True, blank=True)
    unique_id = models.CharField(max_length=255, default=uuid.uuid4)
    bound_to_user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return f'{self.credits_amount} credits - {self.unique_id} - {self.bound_to_user} - {self.buyer_email}'


def user_directory_path(instance, filename):
    email = instance.user.email or 'no_email'
    type = instance.type
    return f'{email}/{type}/{filename}'


class UploadedImage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to=user_directory_path, null=True, blank=True)
    thumbnail = models.ImageField(upload_to=user_directory_path, null=True, blank=True)
    image_filename = models.CharField(max_length=255, null=True, blank=True)
    thumbnail_filename = models.CharField(max_length=255, null=True, blank=True)
    app_name = models.CharField(max_length=255, default='background_remover')
    type = models.CharField(max_length=255, default='user_uploaded')  # user_uploaded, processed, free
    additional_json = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.email} - {self.type} - {self.app_name}'

    def delete(self, using=None, keep_parents=False):
        delete_from_aws(self)
        super().delete(using=using, keep_parents=keep_parents)

    def save(
            self, force_insert=False, force_update=False, using=None, update_fields=None
    ):
        if UploadedImage.objects.filter(user=self.user, type=self.type).count() >= settings.MAX_IMAGES_PER_USER:
            UploadedImage.objects.filter(user=self.user, type=self.type).order_by('created_at')[0].delete()

        super().save(force_insert, force_update, using, update_fields)


class TimeTaken(models.Model):
    time_taken = models.FloatField(default=0)
    app_name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.app_name} - {self.time_taken} seconds'

    def save(
            self, force_insert=False, force_update=False, using=None, update_fields=None
    ):
        while TimeTaken.objects.filter(app_name=self.app_name).count() >= 50:
            print('deleting old time_taken in model; loop')
            TimeTaken.objects.filter(app_name=self.app_name).order_by('created_at')[0].delete()

        super().save(force_insert, force_update, using, update_fields)


class Redirection(models.Model):
    name = models.CharField(max_length=255)
    url = models.URLField()

    def __str__(self):
        return self.name + ' - ' + self.url


class AdminSetting(models.Model):
    name = models.CharField(max_length=30)
    value = models.BooleanField(default=False)

    def __str__(self):
        return self.name + ' - ' + str(self.value)


class RunpodResult(models.Model):
    job_id = models.CharField(max_length=255)
    response = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.job_id + ' - ' + str(self.response)