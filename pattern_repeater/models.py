from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from parent.models import User


class PatternRepeaterOptions(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    number_of_repeats_width = models.IntegerField(default=3, validators=[MinValueValidator(2), MaxValueValidator(30)])
    number_of_repeats_height = models.IntegerField(default=3, validators=[MinValueValidator(2), MaxValueValidator(30)])
    max_dimension_output = models.IntegerField(default=6000,
                                               validators=[MinValueValidator(1000), MaxValueValidator(12000)])

    def __str__(self):
        return self.user.email + ' - ' + str(self.number_of_repeats_width) + ' x ' + str(
            self.number_of_repeats_height) + ' - ' + str(self.max_dimension_output)
