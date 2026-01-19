from django.urls import path
from . import views

urlpatterns = [
    path('cart/<int:customer_id>/', views.CartView.as_view(), name='view_cart'),
    path('cart/<int:customer_id>/count/', views.CartCountView.as_view(), name='cart_count'),
    path('cart/<int:customer_id>/clear/', views.ClearCartView.as_view(), name='clear_cart'),
    path('cart/<int:customer_id>/checkout/', views.CheckoutView.as_view(), name='checkout'),
    path('cart/add/', views.AddToCartView.as_view(), name='add_to_cart'),
    path('cart/items/<int:item_id>/', views.UpdateCartItemView.as_view(), name='update_cart_item'),
    path('cart/items/<int:item_id>/remove/', views.RemoveFromCartView.as_view(), name='remove_from_cart'),
]
