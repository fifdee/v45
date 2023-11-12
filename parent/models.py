import uuid

from django.contrib.auth.models import User
from django.db import models


# Create your models here.
class UsageCost(models.Model):
    name = models.CharField(max_length=255)
    cost = models.IntegerField(default=0)


class UUID(models.Model):
    unique_id = models.CharField(max_length=255, unique=True)
    user = models.ManyToManyField(User)  # in case JS generated UUID is not unique (unlikely)
    credits = models.IntegerField(default=50)
    created_at = models.DateTimeField(auto_now_add=True)


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    credits = models.IntegerField(default=100)


class CreditsPack(models.Model):  # create automatically via API call (Etsy sale)
    credits_amount = models.IntegerField()
    unique_id = models.CharField(max_length=255, default=uuid.uuid4)
    bound_to_user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)


class UploadedImage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='uploaded_images/')
    created_at = models.DateTimeField(auto_now_add=True)


class ProcessedImage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='processed_images/')
    created_at = models.DateTimeField(auto_now_add=True)
