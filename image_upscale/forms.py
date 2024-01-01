from django import forms

from image_upscale.models import ImageUpscaleOptions


class ImageUpscaleOptionsForm(forms.ModelForm):
    class Meta:
        model = ImageUpscaleOptions
        fields = ['factor']

        labels = {
            'factor': 'Image upscale factor',
        }
