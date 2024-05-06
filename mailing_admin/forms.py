from django import forms

from mailing_admin.models import EmailMailing


class EmailMailingForm(forms.ModelForm):
    class Meta:
        model = EmailMailing
        fields = ['email_from', 'email_to', 'subject', 'message']
        widgets = {
            'email_from': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'From'}),
            'email_to': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'To'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Subject'}),
            'message': forms.Textarea(attrs={'class': 'form-control'}),
        }
