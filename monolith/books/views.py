from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Book


def book_list(request):
    """Xem danh sách sách"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    # Lấy tham số tìm kiếm và sắp xếp
    search = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'title')
    
    # Query sách
    books = Book.objects.all()
    
    # Tìm kiếm theo title hoặc author
    if search:
        books = books.filter(title__icontains=search) | books.filter(author__icontains=search)
    
    # Sắp xếp
    if sort_by == 'price_asc':
        books = books.order_by('price')
    elif sort_by == 'price_desc':
        books = books.order_by('-price')
    elif sort_by == 'title':
        books = books.order_by('title')
    elif sort_by == 'author':
        books = books.order_by('author')
    
    context = {
        'books': books,
        'search': search,
        'sort_by': sort_by,
        'customer_name': request.session.get('customer_name'),
    }
    return render(request, 'books/book_list.html', context)


def book_detail(request, book_id):
    """Xem chi tiết sách"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    book = get_object_or_404(Book, id=book_id)
    
    context = {
        'book': book,
        'customer_name': request.session.get('customer_name'),
    }
    return render(request, 'books/book_detail.html', context)
