import asyncio
import sys

from asgiref.sync import async_to_sync
from django import forms
from allauth.account.forms import SignupForm
from django.core.exceptions import ValidationError

from v45_api.verify_email import verify_email, _verify_email


# class CustomSignupForm(SignupForm):
#     def clean_email(self):
#         email = self.cleaned_data.get("email")
#
#         if sys.platform == "win32":
#             asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
#
#         verified = async_to_sync(_verify_email)(email, timeout=10, verify=True)
#         if not verified:
#             raise ValidationError("Provided e-mail address was not valid.")
#
#         return email
#
#     def save(self, request):
#         user = super().save(request)
#         # Any additional actions on `user` here
#         return user


class CreditsPackCodeForm(forms.Form):
    unique_id = forms.CharField(max_length=100, required=True)


class ImageAsUrlCheck(forms.Form):
    image = forms.URLField(max_length=1000, required=True)
    thumbnail = forms.URLField(max_length=1000, required=True)


class ImageAsFileCheck(forms.Form):
    image = forms.ImageField(required=True)
    thumbnail = forms.ImageField(required=True)
