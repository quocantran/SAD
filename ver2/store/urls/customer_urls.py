"""
Customer URLs - Các route liên quan đến khách hàng
"""
from django.urls import path
from store.views import customer_views

app_name = 'customers'

urlpatterns = [
    path('', customer_views.home, name='home'),
    path('register/', customer_views.register, name='register'),
    path('login/', customer_views.login, name='login'),
    path('logout/', customer_views.logout, name='logout'),
    path('profile/', customer_views.profile, name='profile'),
    
    # Quản lý địa chỉ
    path('address/add/', customer_views.add_address, name='add_address'),
    path('address/edit/<int:address_id>/', customer_views.edit_address, name='edit_address'),
    path('address/delete/<int:address_id>/', customer_views.delete_address, name='delete_address'),
    path('address/set-default/<int:address_id>/', customer_views.set_default_address, name='set_default_address'),
]
