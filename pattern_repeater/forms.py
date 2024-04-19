from django import forms
from django.forms import TextInput, NumberInput

from pattern_repeater.models import PatternRepeaterOptions


class PatternRepeaterOptionsForm(forms.ModelForm):
    class Meta:
        model = PatternRepeaterOptions
        exclude = ['user', 'images_from_server_chosen_option']

        labels = {
            'number_of_repeats_width': 'Number of tiles repeated (horizontally)',
            'number_of_repeats_height': 'Number of tiles repeated (vertically)',
            'max_dimension_output': 'Max dimension of output image for bigger side (px)'
        }
