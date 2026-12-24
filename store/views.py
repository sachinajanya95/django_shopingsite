from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, render, redirect
from django.views.decorators.http import require_http_methods, require_POST

from .models import Cart, Order, OrderItem, Product

def home(request):
    products = Product.objects.all()
    return render(request, 'store/home.html', {'products': products})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
    )
    if not created:
        item.quantity += 1
        item.save(update_fields=['quantity'])
    return redirect('home')

@login_required
def cart(request):
    items = Cart.objects.filter(user=request.user)

    total = sum(item.total_price() for item in items)

    return render(request, 'store/cart.html', {
        'items': items,
        'total': total
    })


@login_required
@require_POST
def update_cart_item(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    try:
        quantity = int(request.POST.get('quantity', ''))
    except ValueError:
        quantity = 0

    if quantity < 1:
        messages.error(request, 'Please enter a quantity of at least 1.')
    else:
        item.quantity = quantity
        item.save(update_fields=['quantity'])

    return redirect('cart')


@login_required
@require_POST
def remove_from_cart(request, item_id):
    item = get_object_or_404(Cart, id=item_id, user=request.user)
    item.delete()
    return redirect('cart')


@login_required
@require_http_methods(['GET', 'POST'])
def checkout(request):
    if request.method == 'POST':
        with transaction.atomic():
            items = list(
                Cart.objects.select_for_update()
                .filter(user=request.user)
                .select_related('product')
            )
            if not items:
                messages.error(request, 'Your cart is empty.')
                return redirect('cart')

            order_items = [
                OrderItem(
                    product=item.product,
                    product_name=item.product.name,
                    quantity=item.quantity,
                    unit_price=Decimal(str(item.product.price)),
                )
                for item in items
            ]
            total = sum(
                (order_item.total_price() for order_item in order_items),
                Decimal('0.00'),
            )
            order = Order.objects.create(user=request.user, total_amount=total)
            for order_item in order_items:
                order_item.order = order
            OrderItem.objects.bulk_create(order_items)
            Cart.objects.filter(id__in=[item.id for item in items]).delete()

        messages.success(request, 'Your order has been placed.')
        return redirect('order_history')

    items = Cart.objects.filter(user=request.user).select_related('product')
    if not items.exists():
        messages.info(request, 'Add items to your cart before checking out.')
        return redirect('cart')

    total = sum(
        (Decimal(str(item.product.price)) * item.quantity for item in items),
        Decimal('0.00'),
    )
    return render(request, 'store/checkout.html', {
        'items': items,
        'total': total,
    })


@login_required
def order_history(request):
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related(Prefetch('items', queryset=OrderItem.objects.select_related('product')))
    )
    return render(request, 'store/order_history.html', {'orders': orders})