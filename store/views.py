from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .forms import CheckoutForm
from .models import Cart, Category, Order, OrderItem, Product

SORT_OPTIONS = {
    'newest': ('-id', 'Newest first'),
    'price_asc': ('price', 'Price: Low to High'),
    'price_desc': ('-price', 'Price: High to Low'),
    'name': ('name', 'Name: A to Z'),
}


def _safe_redirect_url(request, default='home'):
    next_url = request.POST.get('next') or request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return default


def home(request):
    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    sort_key = request.GET.get('sort', 'newest').strip()
    in_stock_only = request.GET.get('in_stock', '') == '1'

    if sort_key not in SORT_OPTIONS:
        sort_key = 'newest'

    products = Product.objects.select_related('category').all()
    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )
    if category_id.isdigit():
        products = products.filter(category_id=int(category_id))
    if in_stock_only:
        products = products.filter(stock__gt=0)

    order_field = SORT_OPTIONS[sort_key][0]
    products = products.order_by(order_field)

    categories = Category.objects.annotate(product_count=Count('products')).order_by('name')
    selected_category_obj = None
    if category_id.isdigit():
        selected_category_obj = next(
            (cat for cat in categories if cat.id == int(category_id)),
            None,
        )

    has_active_filters = bool(
        query or category_id.isdigit() or in_stock_only or sort_key != 'newest'
    )

    return render(request, 'store/home.html', {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'selected_category_obj': selected_category_obj,
        'selected_sort': sort_key,
        'sort_options': SORT_OPTIONS,
        'in_stock_only': in_stock_only,
        'has_active_filters': has_active_filters,
    })


def product_detail(request, product_id):
    product = get_object_or_404(
        Product.objects.select_related('category'),
        id=product_id,
    )
    cart_qty = 0
    if request.user.is_authenticated:
        existing = Cart.objects.filter(user=request.user, product=product).first()
        cart_qty = existing.quantity if existing else 0

    max_addable = max(0, product.stock - cart_qty)

    related_qs = Product.objects.select_related('category').exclude(id=product.id)
    if product.category_id:
        related_products = list(related_qs.filter(category_id=product.category_id)[:4])
        if len(related_products) < 4:
            exclude_ids = [product.id] + [p.id for p in related_products]
            extras = list(
                Product.objects.select_related('category')
                .exclude(id__in=exclude_ids)[: 4 - len(related_products)]
            )
            related_products.extend(extras)
    else:
        related_products = list(related_qs[:4])

    return render(request, 'store/product_detail.html', {
        'product': product,
        'cart_qty': cart_qty,
        'max_addable': max_addable,
        'related_products': related_products,
    })


@login_required
def add_to_cart(request, product_id):
    raw_qty = request.POST.get('quantity') if request.method == 'POST' else request.GET.get('quantity')
    try:
        quantity = int(raw_qty) if raw_qty is not None and raw_qty != '' else 1
    except ValueError:
        messages.error(request, 'Please enter a valid quantity.')
        return redirect(_safe_redirect_url(request))

    if quantity < 1:
        messages.error(request, 'Please enter a quantity of at least 1.')
        return redirect(_safe_redirect_url(request))

    with transaction.atomic():
        product = get_object_or_404(Product.objects.select_for_update(), id=product_id)
        if product.stock < 1:
            messages.error(request, f'{product.name} is out of stock.')
            return redirect(_safe_redirect_url(request))

        item = (
            Cart.objects.select_for_update()
            .filter(user=request.user, product=product)
            .first()
        )
        new_quantity = (item.quantity if item else 0) + quantity
        if new_quantity > product.stock:
            messages.error(request, f'Only {product.stock} {product.name} available.')
        elif item:
            item.quantity = new_quantity
            item.save(update_fields=['quantity'])
            messages.success(
                request,
                f'Added {quantity} more "{product.name}" to your cart ({new_quantity} total).',
            )
        else:
            Cart.objects.create(user=request.user, product=product, quantity=quantity)
            messages.success(
                request,
                f'Added "{product.name}" (×{quantity}) to your cart.',
            )

    return redirect(_safe_redirect_url(request))


@login_required
def cart(request):
    items = list(
        Cart.objects.filter(user=request.user)
        .select_related('product', 'product__category')
        .order_by('-id')
    )
    total = sum((item.total_price() for item in items), Decimal('0.00'))
    total_units = sum(item.quantity for item in items)
    has_stock_issues = any(item.quantity > item.product.stock for item in items)

    return render(request, 'store/cart.html', {
        'items': items,
        'total': total,
        'total_units': total_units,
        'has_stock_issues': has_stock_issues,
    })


@login_required
@require_POST
def update_cart_item(request, item_id):
    item = get_object_or_404(
        Cart.objects.select_related('product'),
        id=item_id,
        user=request.user,
    )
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
        messages.success(
            request,
            f'Updated "{item.product.name}" quantity to {quantity}.',
        )

    return redirect('cart')


@login_required
@require_POST
def remove_from_cart(request, item_id):
    item = get_object_or_404(
        Cart.objects.select_related('product'),
        id=item_id,
        user=request.user,
    )
    product_name = item.product.name
    item.delete()
    messages.info(request, f'Removed "{product_name}" from your cart.')
    return redirect('cart')


@login_required
@require_POST
def clear_cart(request):
    deleted_count, _ = Cart.objects.filter(user=request.user).delete()
    if deleted_count:
        messages.info(request, 'Your cart has been cleared.')
    return redirect('cart')


@login_required
@require_http_methods(['GET', 'POST'])
def checkout(request):
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if not form.is_valid():
            items = list(
                Cart.objects.filter(user=request.user)
                .select_related('product', 'product__category')
            )
            total = sum((item.total_price() for item in items), Decimal('0.00'))
            messages.error(request, 'Please fix the errors in your shipping details.')
            return render(request, 'store/checkout.html', {
                'items': items,
                'total': total,
                'form': form,
            })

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
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = total
            order.status = Order.STATUS_CONFIRMED
            order.save()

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

        messages.success(request, f'Your order has been placed. Order #{order.id} is confirmed!')
        return redirect('order_history')

    items = list(
        Cart.objects.filter(user=request.user)
        .select_related('product', 'product__category')
    )
    if not items:
        messages.info(request, 'Add items to your cart before checking out.')
        return redirect('cart')

    if any(item.quantity > item.product.stock for item in items):
        messages.error(
            request,
            'Some cart items are no longer available in the requested quantities.',
        )
        return redirect('cart')

    total = sum((item.total_price() for item in items), Decimal('0.00'))
    full_name = request.user.get_full_name() or request.user.username
    form = CheckoutForm(initial={
        'full_name': full_name,
        'email': request.user.email,
        'payment_method': Order.PAYMENT_COD,
    })
    return render(request, 'store/checkout.html', {
        'items': items,
        'total': total,
        'form': form,
    })


@login_required
def order_history(request):
    orders = list(
        Order.objects.filter(user=request.user)
        .prefetch_related(
            Prefetch(
                'items',
                queryset=OrderItem.objects.select_related('product', 'product__category'),
            )
        )
    )
    return render(request, 'store/order_history.html', {
        'orders': orders,
        'order_count': len(orders),
    })