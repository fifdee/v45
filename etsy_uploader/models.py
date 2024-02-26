from django.db import models

from parent.models import UserProfile


class EtsyToken(models.Model):
    user_profile = models.OneToOneField(UserProfile, on_delete=models.CASCADE, related_name='etsytoken')
    access_token = models.CharField(max_length=255, default='')
    token_type = models.CharField(max_length=50, default='Bearer')
    expires_in = models.IntegerField(default=3600)
    refresh_token = models.CharField(max_length=255, default='')
    token_age = models.DateTimeField(auto_now_add=True)
    state = models.CharField(max_length=255, blank=True, null=True)
    code_verifier = models.CharField(max_length=255, blank=True, null=True)
    code_challenge = models.CharField(max_length=255, blank=True, null=True)
    code = models.CharField(max_length=255, blank=True, null=True)