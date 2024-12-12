from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.account.models import EmailAddress
from allauth.exceptions import ImmediateHttpResponse
from django.shortcuts import render


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        if sociallogin.is_existing:
            print('social login - existing account')
            return

        email = sociallogin.user.email
        if email:
            try:
                existing_user = EmailAddress.objects.get(email=email)

                # Instead of redirecting to login, show the authentication_error.html template
                error_message = "This email address is already registered. Please sign in using your email and password."

                print('social login - user previously signed up with email and password')
                return render(
                    request,
                    'socialaccount/authentication_error.html',
                    {'error_message': error_message}
                )

            except EmailAddress.DoesNotExist:
                print('social login - new account')
                pass