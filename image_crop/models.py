from django.db import models

from parent.models import User


class ImageCropOptions(models.Model):
    X_ALIGN_CHOICES = [
        ('left', 'left'),
        ('center', 'center'),
        ('right', 'right'),
    ]
    Y_ALIGN_CHOICES = [
        ('top', 'top'),
        ('center', 'center'),
        ('bottom', 'bottom'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    x_align = models.CharField(max_length=10, default='center', choices=X_ALIGN_CHOICES)
    y_align = models.CharField(max_length=10, default='center', choices=Y_ALIGN_CHOICES)
    ar1_1 = models.BooleanField(default=True)
    ar3_4 = models.BooleanField(default=True)
    ar4_5 = models.BooleanField(default=True)
    ar5_7 = models.BooleanField(default=True)
    ar2_3 = models.BooleanField(default=True)
    ar83_117 = models.BooleanField(default=True)
    ar11_14 = models.BooleanField(default=True)
    ar4_3 = models.BooleanField(default=False)
    ar5_4 = models.BooleanField(default=False)
    ar7_5 = models.BooleanField(default=False)
    ar3_2 = models.BooleanField(default=False)
    ar117_83 = models.BooleanField(default=False)
    ar14_11 = models.BooleanField(default=False)

    images_from_server_chosen_option = models.CharField(max_length=100, default='Image Upscale')

    def __str__(self):
        return self.user.email + ' - '
