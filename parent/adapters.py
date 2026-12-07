from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.account.models import EmailAddress
from allauth.core.exceptions import ImmediateHttpResponse
from django.shortcuts import render


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        if sociallogin.is_existing:
            return

        email = sociallogin.user.email
        if email and EmailAddress.objects.filter(email__iexact=email).exists():
            # allauth ignores return values from this hook; raise to stop login.
            error_message = "This email address is already registered. Please sign in using your email and password."
            raise ImmediateHttpResponse(render(
                request,
                'socialaccount/authentication_error.html',
                {'error_message': error_message}
            ))
