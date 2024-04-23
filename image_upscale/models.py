from django.db import models

from parent.models import User


class ImageUpscaleOptions(models.Model):
    Model = [
        ("RealESRGAN_x4plus", "Upscale 4x - photos / generic"),
        ("RealESRGAN_x4plus_anime_6B", "Upscale 4x - cartoon / anime"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    model = models.CharField(max_length=200, choices=Model, default="RealESRGAN_x4plus")

    images_from_server_chosen_option = models.CharField(max_length=100, default='Image Generator')

    def __str__(self):
        return self.user.email + ' - ' + self.model
