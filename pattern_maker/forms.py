from django import forms
from django.forms import TextInput, NumberInput

from pattern_maker.models import PatternMakerOptions


class PatternMakerOptionsForm(forms.ModelForm):
    class Meta:
        model = PatternMakerOptions
        exclude = ['user', 'images_from_server_chosen_option']

        widgets = {
            'chosen_background_color': TextInput(attrs={'type': 'color'}),
            'chosen_svg_color': TextInput(attrs={'type': 'color'}),
        }

        labels = {
            'canvas_interior_width': 'Output pattern width (pixels)',
            'canvas_interior_height': 'Output pattern height (pixels)',
            'selected_option_max_image_size': 'Max image size (% of pattern size)',
            'selected_option_rotation': 'Pasted image rotation',
            'selected_option_horizontal_flip': 'Horizontal flip',
            'selected_option_svg_color': 'SVG color (applicable to monocolor SVGs only)',
            'selected_option_background_color': 'Background color',
            'selected_option_placement': 'Images placement',
            'chosen_background_color': 'Pick your color',
        }
