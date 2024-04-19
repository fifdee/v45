from django import forms

from image_crop.models import ImageCropOptions


class ImageCropOptionsForm(forms.ModelForm):
    class Meta:
        model = ImageCropOptions
        exclude = ['user', 'images_from_server_chosen_option']

        labels = {
            'x_align': 'Horizontal alignment',
            'y_align': 'Vertical alignment',
            'ar1_1': 'Square 1:1',
            'ar3_4': 'Portrait 3:4 (canvas sizes: 3x4, 6x8, 9x12, 12x16, 18x24, 30x40, 36x48)',
            'ar4_5': 'Portrait 4:5 (canvas sizes: 4x5, 8x10, 16x20, 24x30, 40x50)',
            'ar5_7': 'Portrait 5:7 (canvas sizes: 5x7, 10x14, 15x21, 20x28, 25x35, 30x42, 35x49, 40x56)',
            'ar2_3': 'Portrait 2:3 (canvas sizes: 2x3, 4x6, 6x9, 8x12, 10x15, 12x18, 16x24, 20x30, 24x36)',
            'ar83_117': 'Portrait 8.3:11.7 (paper size)',
            'ar11_14': 'Portrait 11:14 (canvas sizes: 11x14, 22x28, 33x42)',
            'ar4_3': 'Landscape 4:3 (canvas sizes: 4x3, 8x6, 12x9, 16x12, 20x15, 24x18, 30x22, 40x30)',
            'ar5_4': 'Landscape 5:4 (canvas sizes: 5x4, 10x8, 20x16, 30x24, 40x32)',
            'ar7_5': 'Landscape 7:5 (canvas sizes: 7x5, 14x10, 21x15, 28x20, 35x25, 42x30, 49x35, 56x40)',
            'ar3_2': 'Landscape 3:2 (canvas sizes: 3x2, 6x4, 9x6, 12x8, 15x10, 18x12, 24x16, 30x20, 36x24)',
            'ar117_83': 'Landscape 11.7:8.3 (paper size)',
            'ar14_11': 'Landscape 14:11 (canvas sizes: 14x11, 28x22, 42x33)',
        }
