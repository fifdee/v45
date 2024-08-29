from django.db import models

from parent.models import UserProfile


# Create your models here.
class PinterestToken(models.Model):
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='pinteresttoken')
    access_token = models.CharField(max_length=1024, default='')
    token_type = models.CharField(max_length=50, default='Bearer')
    expires_in = models.IntegerField(
        default=2582000)  # 30 days in seconds, but we will refresh the token before it expires
    refresh_token = models.CharField(max_length=1024, default='')
    token_age = models.DateTimeField(auto_now_add=True)
    state = models.CharField(max_length=1024, blank=True, null=True)
    code = models.CharField(max_length=1024, blank=True, null=True)

    def __str__(self):
        return f'{self.user_profile.user.username} - Pinterest Token'