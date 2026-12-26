from django.urls import path
from .views import (
    add_to_cart,
    cart,
    checkout,
    clear_cart,
    home,
    order_history,
    product_detail,
    remove_from_cart,
    update_cart_item,
)

urlpatterns = [
    path('', home, name='home'),
    path('products/<int:product_id>/', product_detail, name='product_detail'),
    path('add/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('cart/', cart, name='cart'),
    path('cart/clear/', clear_cart, name='clear_cart'),
    path('cart/<int:item_id>/update/', update_cart_item, name='update_cart_item'),
    path('cart/<int:item_id>/remove/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout, name='checkout'),
    path('orders/', order_history, name='order_history'),
]