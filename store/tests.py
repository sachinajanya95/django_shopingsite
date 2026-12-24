from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Cart, Category, Order, OrderItem, Product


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
            stock=10,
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

    def test_checkout_creates_order_items_and_clears_only_current_cart(self):
        other_user = User.objects.create_user(
            username='other-shopper',
            password='test-password-123',
        )
        Cart.objects.create(user=self.user, product=self.product, quantity=2)
        Cart.objects.create(user=other_user, product=self.product, quantity=3)
        self.client.force_login(self.user)

        response = self.client.post(reverse('checkout'), follow=True)

        self.assertRedirects(response, reverse('order_history'))
        order = Order.objects.get(user=self.user)
        order_item = OrderItem.objects.get(order=order)
        self.assertEqual(order.total_amount, 200)
        self.assertEqual(order_item.product_name, self.product.name)
        self.assertEqual(order_item.quantity, 2)
        self.assertEqual(order_item.unit_price, 100)
        self.assertFalse(Cart.objects.filter(user=self.user).exists())
        self.assertTrue(Cart.objects.filter(user=other_user).exists())
        self.assertContains(response, 'Your order has been placed.')

    def test_checkout_get_reviews_cart_without_creating_order(self):
        Cart.objects.create(user=self.user, product=self.product, quantity=2)
        self.client.force_login(self.user)

        response = self.client.get(reverse('checkout'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total'], 200)
        self.assertFalse(Order.objects.exists())

    def test_empty_cart_cannot_be_checked_out(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('checkout'), follow=True)

        self.assertRedirects(response, reverse('cart'))
        self.assertFalse(Order.objects.exists())
        self.assertContains(response, 'Your cart is empty.')

    def test_order_history_only_shows_signed_in_users_orders(self):
        order = Order.objects.create(user=self.user, total_amount=100)
        OrderItem.objects.create(
            order=order,
            product=self.product,
            product_name=self.product.name,
            quantity=1,
            unit_price=100,
        )
        other_user = User.objects.create_user(
            username='other-shopper',
            password='test-password-123',
        )
        Order.objects.create(user=other_user, total_amount=500)
        self.client.force_login(self.user)

        response = self.client.get(reverse('order_history'))

        self.assertEqual(list(response.context['orders']), [order])
        self.assertContains(response, 'Test product')
        self.assertNotContains(response, 'Order total: ₹ 500')

    def test_product_search_and_category_filter(self):
        category = Category.objects.create(name='Electronics')
        product = Product.objects.create(
            name='Wireless headphones',
            price=200,
            description='Noise-cancelling audio',
            category=category,
            stock=5,
        )
        Product.objects.create(
            name='Desk lamp',
            price=40,
            description='Wireless-style light',
            stock=4,
        )

        response = self.client.get(
            reverse('home'),
            {'q': 'noise', 'category': category.id},
        )

        self.assertEqual(list(response.context['products']), [product])
        self.assertContains(response, 'Electronics')

    def test_product_detail_shows_description_category_and_stock(self):
        category = Category.objects.create(name='Electronics')
        self.product.category = category
        self.product.stock = 4
        self.product.save()

        response = self.client.get(
            reverse('product_detail', args=[self.product.id]),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test description')
        self.assertContains(response, 'Electronics')
        self.assertContains(response, '4 in stock')

    def test_checkout_decreases_stock(self):
        Cart.objects.create(user=self.user, product=self.product, quantity=3)
        self.client.force_login(self.user)

        response = self.client.post(reverse('checkout'))

        self.assertRedirects(response, reverse('order_history'))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 7)

    def test_checkout_is_blocked_when_cart_exceeds_available_stock(self):
        self.product.stock = 1
        self.product.save(update_fields=['stock'])
        Cart.objects.create(user=self.user, product=self.product, quantity=2)
        self.client.force_login(self.user)

        get_response = self.client.get(reverse('checkout'), follow=True)
        post_response = self.client.post(reverse('checkout'), follow=True)

        self.product.refresh_from_db()
        self.assertEqual(get_response.redirect_chain[-1][0], reverse('cart'))
        self.assertContains(post_response, 'Not enough stock')
        self.assertFalse(Order.objects.filter(user=self.user).exists())
        self.assertEqual(self.product.stock, 1)
        self.assertTrue(Cart.objects.filter(user=self.user).exists())

    def test_add_to_cart_rejects_out_of_stock_product(self):
        self.product.stock = 0
        self.product.save(update_fields=['stock'])
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('add_to_cart', args=[self.product.id]),
            follow=True,
        )

        self.assertContains(response, 'is out of stock')
        self.assertFalse(Cart.objects.filter(user=self.user).exists())

    def test_cart_quantity_cannot_be_updated_above_available_stock(self):
        self.product.stock = 3
        self.product.save(update_fields=['stock'])
        item = Cart.objects.create(user=self.user, product=self.product, quantity=2)
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('update_cart_item', args=[item.id]),
            {'quantity': '4'},
            follow=True,
        )

        item.refresh_from_db()
        self.assertEqual(item.quantity, 2)
        self.assertContains(response, 'Only 3 Test product available')
