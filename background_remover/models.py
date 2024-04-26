from django.db import models

from parent.models import User


class BackgroundRemoverOptions(models.Model):
    Method = [
        ("u2net", "General purpose (default)"),
        ("isnet", "Alternative (experimental)")
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    method = models.CharField(max_length=255, choices=Method, default='u2net')

    images_from_server_chosen_option = models.CharField(max_length=100, default='Image Generator')

    def __str__(self):
        return self.user.email + ' - ' + self.method
