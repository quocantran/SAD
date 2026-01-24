"""
URL Configuration for Bookstore Ver2
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('store.urls.customer_urls')),
    path('books/', include('store.urls.book_urls')),
    path('cart/', include('store.urls.order_urls')),
    path('staff/', include('store.urls.staff_urls')),
]
