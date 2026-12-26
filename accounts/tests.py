from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountsTests(TestCase):
    def test_signup_with_optional_email_logs_in(self):
        response = self.client.post(reverse('signup'), {
            'username': 'maya',
            'email': 'maya@example.com',
            'password1': 'strong-test-password-123',
            'password2': 'strong-test-password-123',
        })
        self.assertRedirects(response, reverse('home'))
        user = User.objects.get(username='maya')
        self.assertEqual(user.email, 'maya@example.com')

    def test_login_preserves_next_redirect(self):
        User.objects.create_user(username='alex', password='strong-test-password-123')
        cart_url = reverse('cart')
        response = self.client.post(
            f"{reverse('login')}?next={cart_url}",
            {'username': 'alex', 'password': 'strong-test-password-123', 'next': cart_url},
        )
        self.assertRedirects(response, cart_url)
