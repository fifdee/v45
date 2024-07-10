from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from parent.models import User


class PatternMakerOptions(models.Model):
    OPTIONS_PLACEMENT = [
        ('fixed', 'fixed placement'),
        ('random', 'random placement'),
        ('random_fixed', 'once random, another time fixed placement'),
    ]

    OPTIONS_ROTATION = [
        ('rot_minus_30_plus_30', '-30 to +30 degrees'),
        ('rot_minus_45_plus_45', '-45 to +45 degrees'),
        ('rot_minus_60_plus_60', '-60 to +60 degrees'),
        ('rot_0_to_360', 'any rotation'),
        ('rot_0', 'do not rotate'),
        ('rot_random', 'random option'),
    ]

    OPTIONS_MAX_IMAGE_SIZE = [
        ('10', '10%'),
        ('15', '15%'),
        ('20', '20%'),
        ('30', '30%'),
        ('40', '40%'),
        ('50', '50%'),
        ('60', '60%'),
    ]

    OPTIONS_HORIZONTAL_FLIP = [
        ('allow', 'allow'),
        ('not_allow', 'do not allow'),
    ]

    OPTIONS_BACKGROUND_COLOR = [
        ('contrast', 'contrasting to images'),
        ('similar', 'similar to images'),
        ('white', 'white'),
        ('black', 'black'),
        ('pastel', 'random pastel'),
        ('random', 'random (curated color palletes)'),
        ('chosen', 'chosen color'),
    ]

    OPTIONS_SVG_COLOR = [
        ('black', 'no change - black'),
        ('white', 'white'),
        ('pastel', 'random pastel'),
        ('random', 'random (curated color palletes)'),
        ('chosen', 'chosen color'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    canvas_interior_width = models.IntegerField(default=1500, validators=[MinValueValidator(500), MaxValueValidator(4000)])
    canvas_interior_height = models.IntegerField(default=1500, validators=[MinValueValidator(500), MaxValueValidator(4000)])
    selected_option_max_image_size = models.CharField(max_length=100, choices=OPTIONS_MAX_IMAGE_SIZE, default=30)
    selected_option_rotation = models.CharField(max_length=100, choices=OPTIONS_ROTATION, default='rot_0_to_360')
    selected_option_horizontal_flip = models.CharField(max_length=100, choices=OPTIONS_HORIZONTAL_FLIP, default='allow')

    selected_option_svg_color = models.CharField(max_length=100, choices=OPTIONS_SVG_COLOR,
                                                        default='random')
    chosen_svg_color = models.CharField(max_length=7, default='#000000')

    selected_option_background_color = models.CharField(max_length=100, choices=OPTIONS_BACKGROUND_COLOR, default='random')
    chosen_background_color = models.CharField(max_length=7, default='#00ff00')

    images_from_server_chosen_option = models.CharField(max_length=100, default='Free to use')
    selected_option_placement = models.CharField(max_length=100, choices=OPTIONS_PLACEMENT, default='fixed')

    def __str__(self):
        return self.user.email + ' - ' + str(self.canvas_interior_width) + 'x' + str(self.canvas_interior_height)
