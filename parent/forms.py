from django import forms


class CreditsPackCodeForm(forms.Form):
    unique_id = forms.CharField(max_length=100, required=True)
