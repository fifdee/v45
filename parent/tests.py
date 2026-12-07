from types import SimpleNamespace

from allauth.account.forms import LoginForm, SignupForm
from allauth.account.models import EmailAddress
from allauth.core.exceptions import ImmediateHttpResponse
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from parent.adapters import CustomSocialAccountAdapter


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class AccountCompatibilityTests(TestCase):
    def setUp(self):
        cache.clear()

    def create_user(self, email='member@example.com'):
        return get_user_model().objects.create_user(
            username=email, email=email, password='A-strong-test-password-1937'
        )

    def test_signup_fields_match_custom_template(self):
        form = SignupForm()
        self.assertEqual(set(form.fields), {'email', 'password1'})
        self.assertTrue(form.fields['email'].required)
        self.assertTrue(form.fields['password1'].required)
        self.assertEqual(LoginForm().fields['login'].widget.input_type, 'email')

    def test_signup_creates_user_and_sends_confirmation(self):
        response = self.client.post(reverse('account_signup'), {
            'email': 'new@example.com',
            'password1': 'A-strong-test-password-1937',
        })
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(email='new@example.com')
        self.assertTrue(user.username)
        self.assertTrue(user.check_password('A-strong-test-password-1937'))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['new@example.com'])
        self.assertTrue(EmailAddress.objects.filter(user=user, verified=False).exists())
        self.assertEqual(str(self.client.session['_auth_user_id']), str(user.pk))

    def test_social_login_stops_on_existing_email_case_insensitively(self):
        user = self.create_user()
        EmailAddress.objects.create(user=user, email=user.email, primary=True)
        sociallogin = SimpleNamespace(is_existing=False, user=SimpleNamespace(email='MEMBER@example.com'))
        request = RequestFactory().get('/accounts/google/login/callback/')
        with self.assertRaises(ImmediateHttpResponse) as caught:
            CustomSocialAccountAdapter().pre_social_login(request, sociallogin)
        self.assertContains(caught.exception.response, 'Please sign in using your email and password.')

    def test_existing_social_account_is_allowed(self):
        sociallogin = SimpleNamespace(is_existing=True)
        self.assertIsNone(CustomSocialAccountAdapter().pre_social_login(None, sociallogin))

    def test_new_social_account_is_allowed(self):
        sociallogin = SimpleNamespace(is_existing=False, user=SimpleNamespace(email='new@example.com'))
        self.assertIsNone(CustomSocialAccountAdapter().pre_social_login(None, sociallogin))

    def test_resend_confirmation_sends_and_rate_limits(self):
        user = self.create_user()
        EmailAddress.objects.create(user=user, email=user.email, primary=True)
        self.client.force_login(user)
        url = reverse('send_email_confirmation')
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [user.email])
        self.assertEqual(self.client.post(url).status_code, 429)
        self.assertEqual(len(mail.outbox), 1)

    def test_resend_does_not_send_to_verified_address(self):
        user = self.create_user()
        EmailAddress.objects.create(user=user, email=user.email, primary=True, verified=True)
        self.client.force_login(user)
        response = self.client.post(reverse('send_email_confirmation'))
        self.assertContains(response, 'already confirmed')
        self.assertEqual(len(mail.outbox), 0)

    def test_resend_supports_users_created_outside_allauth(self):
        user = self.create_user()
        self.client.force_login(user)
        self.assertEqual(self.client.post(reverse('send_email_confirmation')).status_code, 200)
        self.assertTrue(EmailAddress.objects.filter(user=user, email=user.email).exists())
        self.assertEqual(len(mail.outbox), 1)

    def test_resend_requires_authenticated_post(self):
        url = reverse('send_email_confirmation')
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url).status_code, 403)
        self.assertEqual(len(mail.outbox), 0)
