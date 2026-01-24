"""
Book URLs - Các route liên quan đến sách
"""
from django.urls import path
from store.views import book_views

app_name = 'books'

urlpatterns = [
    path('', book_views.book_list, name='book_list'),
    path('<int:book_id>/', book_views.book_detail, name='book_detail'),
    path('category/<int:category_id>/', book_views.books_by_category, name='books_by_category'),
    path('search/', book_views.search_books, name='search'),
]
