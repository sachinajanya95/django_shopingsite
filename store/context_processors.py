from django.db.models import Sum

from .models import Cart, Category


def store_globals(request):
    cart_item_count = 0
    if request.user.is_authenticated:
        cart_item_count = (
            Cart.objects.filter(user=request.user).aggregate(total=Sum('quantity'))['total']
            or 0
        )

    return {
        'cart_item_count': cart_item_count,
        'nav_categories': Category.objects.all()[:8],
    }
