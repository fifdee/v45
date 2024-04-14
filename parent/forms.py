from django import forms


class CreditsPackCodeForm(forms.Form):
    unique_id = forms.CharField(max_length=100, required=True)


class ImageAsUrlCheck(forms.Form):
    image = forms.URLField(max_length=1000, required=True)
    thumbnail = forms.URLField(max_length=1000, required=True)


class ImageAsFileCheck(forms.Form):
    image = forms.ImageField(required=True)
    thumbnail = forms.ImageField(required=True)