from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404, render, redirect
from django.views.decorators.http import require_http_methods, require_POST

from .models import Cart, Category, Order, OrderItem, Product

def home(request):
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '')
    products = Product.objects.select_related('category').all()
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )
    if category_id.isdigit():
        products = products.filter(category_id=category_id)

    return render(request, 'store/home.html', {
        'products': products,
        'categories': Category.objects.all(),
        'query': query,
        'selected_category': category_id,
    })


def product_detail(request, product_id):
    product = get_object_or_404(
        Product.objects.select_related('category'),
        id=product_id,
    )
    return render(request, 'store/product_detail.html', {'product': product})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if product.stock < 1:
        messages.error(request, f'{product.name} is out of stock.')
        return redirect('home')

    item = Cart.objects.filter(user=request.user, product=product).first()
    if item and item.quantity >= product.stock:
        messages.error(request, f'Only {product.stock} {product.name} available.')
    elif item:
        item.quantity += 1
        item.save(update_fields=['quantity'])
    else:
        Cart.objects.create(user=request.user, product=product)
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
    elif quantity > item.product.stock:
        messages.error(
            request,
            f'Only {item.product.stock} {item.product.name} available.',
        )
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

            quantities_by_product = {}
            for item in items:
                quantities_by_product[item.product_id] = (
                    quantities_by_product.get(item.product_id, 0) + item.quantity
                )
            products_by_id = {
                product.id: product
                for product in Product.objects.select_for_update()
                .filter(id__in=quantities_by_product)
                .order_by('id')
            }
            unavailable = [
                products_by_id[product_id].name
                for product_id, quantity in quantities_by_product.items()
                if products_by_id[product_id].stock < quantity
            ]
            if unavailable:
                messages.error(
                    request,
                    f'Not enough stock for {", ".join(unavailable)}. '
                    'Please adjust your cart.',
                )
                return redirect('cart')

            order_items = [
                OrderItem(
                    product=products_by_id[item.product_id],
                    product_name=products_by_id[item.product_id].name,
                    quantity=item.quantity,
                    unit_price=Decimal(str(products_by_id[item.product_id].price)),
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
            for product_id, quantity in quantities_by_product.items():
                product = products_by_id[product_id]
                product.stock -= quantity
                product.save(update_fields=['stock'])
            Cart.objects.filter(
                user=request.user,
                id__in=[item.id for item in items],
            ).delete()

        messages.success(request, 'Your order has been placed.')
        return redirect('order_history')

    items = Cart.objects.filter(user=request.user).select_related('product')
    if not items.exists():
        messages.info(request, 'Add items to your cart before checking out.')
        return redirect('cart')

    if any(item.quantity > item.product.stock for item in items):
        messages.error(request, 'Some cart items are no longer available in the requested quantities.')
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