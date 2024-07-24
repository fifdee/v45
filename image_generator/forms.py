from django import forms

from image_generator.models import ImageGeneratorOptions


class ImageGeneratorOptionsForm(forms.ModelForm):
    class Meta:
        model = ImageGeneratorOptions
        fields = ['prompt', 'style', 'color', 'lightning']

        labels = {
            'prompt': 'Describe your image',
            'style': 'Style',
            'color': 'Color',
            'lightning': 'Lightning',
        }
