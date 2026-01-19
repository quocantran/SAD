from django.urls import path
from . import views

urlpatterns = [
    path('books/', views.BookListView.as_view(), name='book_list'),
    path('books/<int:book_id>/', views.BookDetailView.as_view(), name='book_detail'),
    path('books/<int:book_id>/stock/', views.BookStockView.as_view(), name='book_stock'),
    path('books/<int:book_id>/validate/', views.BookValidateView.as_view(), name='book_validate'),
    path('books/<int:book_id>/decrease-stock/', views.BookDecreaseStockView.as_view(), name='book_decrease_stock'),
]
