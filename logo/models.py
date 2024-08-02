from django.db import models

from parent.models import User


class LogoOptions(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    images_from_server_chosen_option = models.CharField(max_length=100, default='Free to use')

    def __str__(self):
        return self.user.email + ' - '
