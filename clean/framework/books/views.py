"""
Book Views - Controllers that use Use Cases
"""
from django.shortcuts import render, redirect, get_object_or_404

from usecases.book_usecases import (
    GetBooksUseCase,
    GetBooksInput,
    GetBookDetailUseCase
)
from infrastructure.repositories import DjangoBookRepository


def get_book_repo():
    return DjangoBookRepository()


def book_list(request):
    """View book catalog"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    use_case = GetBooksUseCase(book_repo=get_book_repo())
    
    input_data = GetBooksInput(
        search=request.GET.get('search', ''),
        sort_by=request.GET.get('sort', 'title')
    )
    
    result = use_case.execute(input_data)
    
    context = {
        'books': result.books,
        'search': result.search,
        'sort_by': result.sort_by,
        'customer_name': request.session.get('customer_name'),
    }
    return render(request, 'books/book_list.html', context)


def book_detail(request, book_id):
    """View book detail"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    use_case = GetBookDetailUseCase(book_repo=get_book_repo())
    book = use_case.execute(book_id)
    
    if not book:
        from django.http import Http404
        raise Http404("Book not found")
    
    context = {
        'book': book,
        'customer_name': request.session.get('customer_name'),
    }
    return render(request, 'books/book_detail.html', context)
