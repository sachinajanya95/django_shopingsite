from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404, render, redirect
from .models import Product, Cart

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