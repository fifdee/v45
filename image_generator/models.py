from django.db import models

from parent.models import User


class ImageGeneratorOptions(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    prompt = models.TextField(default="Pirate ship in a galaxy")

    def __str__(self):
        return self.user.email + ' - ' + self.prompt
