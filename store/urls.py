from django.urls import path
from .views import (
    add_to_cart,
    cart,
    checkout,
    home,
    order_history,
    remove_from_cart,
    update_cart_item,
)

urlpatterns = [
    path('', home, name='home'),
    path('add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/', cart, name='cart'),
    path('cart/<int:item_id>/update/', update_cart_item, name='update_cart_item'),
    path('cart/<int:item_id>/remove/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout, name='checkout'),
    path('orders/', order_history, name='order_history'),
]