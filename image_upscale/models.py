from django.db import models

from parent.models import User


class ImageUpscaleOptions(models.Model):
    Factor = {
        2: "Upscale 2x",
        3: "Upscale 3x",
        4: "Upscale 4x"
    }

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    factor = models.IntegerField(choices=Factor, default=2)

    def __str__(self):
        return self.user.email + ' - ' + self.factor
