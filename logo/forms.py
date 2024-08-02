from django import forms

from logo.models import LogoOptions


class LogoOptionsForm(forms.ModelForm):
    class Meta:
        model = LogoOptions
        exclude = ['user', 'images_from_server_chosen_option']

        labels = {

        }
