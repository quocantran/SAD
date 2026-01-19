"""
URL configuration for Clean Architecture Bookstore
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('framework.accounts.urls')),
    path('books/', include('framework.books.urls')),
    path('cart/', include('framework.cart.urls')),
]
