from django.contrib.auth.decorators import login_required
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

    total = sum([item.total_price() for item in items])

    return render(request, 'store/cart.html', {
        'items': items,
        'total': total
    })