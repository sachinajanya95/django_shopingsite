from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Cart, Product


class AccountAndCartTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='shopper',
            password='test-password-123',
        )
        self.product = Product.objects.create(
            name='Test product',
            price=100,
            description='Test description',
        )

    def test_signup_logs_in_new_user(self):
        response = self.client.post(reverse('signup'), {
            'username': 'new-shopper',
            'password1': 'strong-test-password-123',
            'password2': 'strong-test-password-123',
        })

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_login_and_logout(self):
        response = self.client.post(reverse('login'), {
            'username': 'shopper',
            'password': 'test-password-123',
        })
        self.assertRedirects(response, reverse('home'))

        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'))

    def test_cart_requires_login(self):
        response = self.client.get(reverse('cart'))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('cart')}",
        )

    def test_cart_belongs_to_logged_in_user_and_merges_quantity(self):
        other_user = User.objects.create_user(
            username='other-shopper',
            password='test-password-123',
        )
        Cart.objects.create(user=other_user, product=self.product, quantity=3)

        self.client.force_login(self.user)
        self.client.get(reverse('add_to_cart', args=[self.product.id]))
        self.client.get(reverse('add_to_cart', args=[self.product.id]))

        cart_item = Cart.objects.get(user=self.user, product=self.product)
        self.assertEqual(cart_item.quantity, 2)
        self.assertFalse(Cart.objects.filter(user=other_user).filter(quantity=2).exists())

    def test_cart_displays_line_totals_and_cart_total(self):
        Cart.objects.create(user=self.user, product=self.product, quantity=3)
        self.client.force_login(self.user)

        response = self.client.get(reverse('cart'))

        self.assertEqual(response.context['total'], 300)
        self.assertContains(response, '₹ 300')

    def test_user_can_update_cart_quantity(self):
        item = Cart.objects.create(user=self.user, product=self.product, quantity=1)
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('update_cart_item', args=[item.id]),
            {'quantity': '4'},
        )

        self.assertRedirects(response, reverse('cart'))
        item.refresh_from_db()
        self.assertEqual(item.quantity, 4)

    def test_invalid_cart_quantity_is_rejected(self):
        item = Cart.objects.create(user=self.user, product=self.product, quantity=2)
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('update_cart_item', args=[item.id]),
            {'quantity': '0'},
            follow=True,
        )

        self.assertRedirects(response, reverse('cart'))
        item.refresh_from_db()
        self.assertEqual(item.quantity, 2)
        self.assertContains(response, 'quantity of at least 1')

    def test_user_can_remove_cart_item(self):
        item = Cart.objects.create(user=self.user, product=self.product)
        self.client.force_login(self.user)

        response = self.client.post(reverse('remove_from_cart', args=[item.id]))

        self.assertRedirects(response, reverse('cart'))
        self.assertFalse(Cart.objects.filter(id=item.id).exists())

    def test_cart_controls_cannot_change_another_users_items(self):
        other_user = User.objects.create_user(
            username='other-shopper',
            password='test-password-123',
        )
        item = Cart.objects.create(user=other_user, product=self.product, quantity=2)
        self.client.force_login(self.user)

        update_response = self.client.post(
            reverse('update_cart_item', args=[item.id]),
            {'quantity': '5'},
        )
        remove_response = self.client.post(
            reverse('remove_from_cart', args=[item.id]),
        )

        self.assertEqual(update_response.status_code, 404)
        self.assertEqual(remove_response.status_code, 404)
        item.refresh_from_db()
        self.assertEqual(item.quantity, 2)
