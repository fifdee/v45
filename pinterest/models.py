from django.db import models
from django.utils.timezone import now

from parent.models import UserProfile, User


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
    boards = models.JSONField(default=dict)
    chosen_board = models.JSONField(default=dict)
    no_banner = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.user_profile.user.username} - Pinterest Token - {self.access_token}'


class PinterestQueueElement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shop_id = models.CharField(max_length=100)
    listing_link = models.CharField(max_length=1024)
    listing_id = models.CharField(max_length=100)
    title = models.CharField(max_length=100)
    description = models.CharField(max_length=800, blank=True, null=True)
    dominant_color = models.CharField(max_length=7, blank=True, null=True)
    board_id = models.CharField(max_length=256)
    preview_image = models.CharField(max_length=2048)  # url
    added_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.email + ' - ' + self.title
