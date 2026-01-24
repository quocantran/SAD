"""
Book Views - Xử lý các request liên quan đến sách
Sử dụng BookDAO để truy cập dữ liệu
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from store.controllers.book.book_dao import BookDAO

ITEMS_PER_PAGE = 6


def book_list(request):
    """Hiển thị danh sách sách"""
    book_dao = BookDAO()
    books = book_dao.get_all_books()
    categories = book_dao.get_all_categories()
    
    # Phân trang
    paginator = Paginator(books, ITEMS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'books/book_list.html', {
        'books': page_obj,
        'page_obj': page_obj,
        'categories': categories
    })


def book_detail(request, book_id):
    """Hiển thị chi tiết sách"""
    book_dao = BookDAO()
    book = book_dao.get_book_by_id(book_id)
    
    if not book:
        messages.error(request, 'Không tìm thấy sách')
        return redirect('books:book_list')
    
    return render(request, 'books/book_detail.html', {'book': book})


def books_by_category(request, category_id):
    """Hiển thị sách theo danh mục"""
    book_dao = BookDAO()
    books = book_dao.get_books_by_category(category_id)
    categories = book_dao.get_all_categories()
    
    # Phân trang
    paginator = Paginator(books, ITEMS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'books/book_list.html', {
        'books': page_obj,
        'page_obj': page_obj,
        'categories': categories,
        'current_category': category_id
    })


def search_books(request):
    """Tìm kiếm sách"""
    keyword = request.GET.get('q', '')
    book_dao = BookDAO()
    
    if keyword:
        books = book_dao.search_books(keyword)
    else:
        books = book_dao.get_all_books()
    
    categories = book_dao.get_all_categories()
    
    # Phân trang
    paginator = Paginator(books, ITEMS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'books/book_list.html', {
        'books': page_obj,
        'page_obj': page_obj,
        'categories': categories,
        'search_keyword': keyword
    })
