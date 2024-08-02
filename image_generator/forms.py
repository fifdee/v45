from django import forms

from image_generator.models import ImageGeneratorOptions


class ImageGeneratorOptionsForm(forms.ModelForm):
    class Meta:
        model = ImageGeneratorOptions
        fields = ['prompt']

        labels = {
            'prompt': 'Describe your image',
        }
