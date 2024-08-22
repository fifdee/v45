from django import forms

from etsy_shop_name_generator.models import EtsyShopNameGeneratorOptions


class EtsyShopNameGeneratorOptionsForm(forms.ModelForm):
    class Meta:
        model = EtsyShopNameGeneratorOptions
        fields = ['search_phrase']

        labels = {
            'search_phrase': 'Comma-separated keywords for idea generation',
        }
