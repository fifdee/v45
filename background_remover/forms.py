from django import forms

from background_remover.models import BackgroundRemoverOptions


class BackgroundRemoverOptionsForm(forms.ModelForm):
    class Meta:
        model = BackgroundRemoverOptions
        fields = ['method']

        labels = {
            'method': 'Background removal method',
        }
