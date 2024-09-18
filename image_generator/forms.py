from django import forms

from image_generator.models import ImageGeneratorOptions


class ImageGeneratorOptionsForm(forms.ModelForm):
    class Meta:
        model = ImageGeneratorOptions
        # fields = ['prompt', 'remove_background', 'cut_edges', 'aspect_ratio', 'number_results', 'keywords']
        fields = ['prompt', 'aspect_ratio', 'number_results', 'keywords']

        labels = {
            'prompt': 'Describe your image',
            # 'remove_background': 'Select if you want to generate an image with a transparent background (removed background).',
            # 'cut_edges': 'Select if you want to cut the edges of object after removing background. This will minimize the effect of the background color outline around the object.',
            'aspect_ratio': 'Output image shape',
            'number_results': 'Number of images to generate',
        }
