"""
Order URLs - Các route liên quan đến giỏ hàng và đơn hàng
"""
from django.urls import path
from store.views import order_views

app_name = 'orders'

urlpatterns = [
    # Giỏ hàng
    path('cart/', order_views.view_cart, name='view_cart'),
    path('cart/add/<int:book_id>/', order_views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:book_id>/', order_views.update_cart, name='update_cart'),
    path('cart/remove/<int:book_id>/', order_views.remove_from_cart, name='remove_from_cart'),
    
    # Đặt hàng
    path('checkout/', order_views.checkout, name='checkout'),
    
    # Đơn hàng
    path('', order_views.order_list, name='order_list'),
    path('<int:order_id>/', order_views.order_detail, name='order_detail'),
    path('<int:order_id>/cancel/', order_views.cancel_order, name='cancel_order'),
]
