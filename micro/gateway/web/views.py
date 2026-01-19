"""
Gateway Views - Web interface that calls microservices
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from .services import CustomerServiceClient, BookServiceClient, CartServiceClient


# ==================== AUTH ====================

def register(request):
    """Handle customer registration"""
    if request.method == 'POST':
        result = CustomerServiceClient.register(
            name=request.POST.get('name', ''),
            email=request.POST.get('email', ''),
            password=request.POST.get('password', ''),
            confirm_password=request.POST.get('confirm_password', '')
        )
        
        if result.get('success'):
            messages.success(request, result.get('message', 'Đăng ký thành công!'))
            return redirect('login')
        else:
            error_msg = result.get('message', '')
            if result.get('errors'):
                for field, errs in result['errors'].items():
                    error_msg = errs[0] if isinstance(errs, list) else errs
                    break
            messages.error(request, error_msg)
    
    return render(request, 'accounts/register.html')


def login(request):
    """Handle customer login"""
    if request.method == 'POST':
        result = CustomerServiceClient.login(
            email=request.POST.get('email', ''),
            password=request.POST.get('password', '')
        )
        
        if result.get('success'):
            customer = result.get('customer', {})
            request.session['customer_id'] = customer.get('id')
            request.session['customer_name'] = customer.get('name')
            request.session['customer_email'] = customer.get('email')
            messages.success(request, result.get('message', 'Đăng nhập thành công!'))
            return redirect('home')
        else:
            messages.error(request, result.get('message', 'Đăng nhập thất bại!'))
    
    return render(request, 'accounts/login.html')


def logout(request):
    """Handle customer logout"""
    request.session.flush()
    messages.success(request, 'Đăng xuất thành công!')
    return redirect('login')


def home(request):
    """Home page"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    return render(request, 'accounts/home.html', {
        'customer_name': request.session.get('customer_name'),
    })


# ==================== BOOKS ====================

def book_list(request):
    """View book catalog"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    search = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'title')
    
    result = BookServiceClient.get_books(search=search, sort=sort_by)
    books = result.get('books', [])
    
    # Convert to objects for template compatibility
    class BookObj:
        def __init__(self, data):
            self.id = data.get('id')
            self.title = data.get('title')
            self.author = data.get('author')
            self.price = data.get('price')
            self.stock = data.get('stock')
    
    book_objects = [BookObj(b) for b in books]
    
    return render(request, 'books/book_list.html', {
        'books': book_objects,
        'search': search,
        'sort_by': sort_by,
        'customer_name': request.session.get('customer_name'),
    })


def book_detail(request, book_id):
    """View book detail"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    result = BookServiceClient.get_book(book_id)
    if not result.get('success'):
        from django.http import Http404
        raise Http404("Book not found")
    
    book = result.get('book', {})
    
    class BookObj:
        def __init__(self, data):
            self.id = data.get('id')
            self.title = data.get('title')
            self.author = data.get('author')
            self.price = data.get('price')
            self.stock = data.get('stock')
    
    return render(request, 'books/book_detail.html', {
        'book': BookObj(book),
        'customer_name': request.session.get('customer_name'),
    })


# ==================== CART ====================

def add_to_cart(request, book_id):
    """Add book to cart"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    quantity = int(request.POST.get('quantity', 1))
    result = CartServiceClient.add_to_cart(customer_id, book_id, quantity)
    
    if result.get('success'):
        messages.success(request, result.get('message', 'Đã thêm vào giỏ hàng!'))
    else:
        messages.error(request, result.get('message', 'Không thể thêm vào giỏ hàng!'))
    
    next_url = request.POST.get('next', 'book_list')
    return redirect(next_url)


def view_cart(request):
    """View cart contents"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    result = CartServiceClient.get_cart(customer_id)
    cart = result.get('cart', {})
    
    # Convert items to objects for template
    class CartItemObj:
        def __init__(self, data):
            self.id = data.get('id')
            self.quantity = data.get('quantity')
            self.subtotal = data.get('subtotal')
            book_data = data.get('book', {})
            self.book = type('Book', (), {
                'id': book_data.get('id'),
                'title': book_data.get('title'),
                'author': book_data.get('author'),
                'price': book_data.get('price'),
                'stock': book_data.get('stock'),
            })()
    
    cart_items = [CartItemObj(item) for item in cart.get('items', [])]
    
    return render(request, 'cart/cart.html', {
        'cart_items': cart_items,
        'total': cart.get('total', 0),
        'item_count': cart.get('item_count', 0),
        'customer_name': request.session.get('customer_name'),
    })


def update_cart_item(request, item_id):
    """Update cart item quantity"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    if request.method == 'POST':
        action = request.POST.get('action', '')
        result = CartServiceClient.update_cart_item(item_id, customer_id, action)
        
        if result.get('success'):
            messages.success(request, result.get('message'))
        else:
            messages.error(request, result.get('message'))
    
    return redirect('view_cart')


def remove_from_cart(request, item_id):
    """Remove item from cart"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    result = CartServiceClient.remove_from_cart(item_id, customer_id)
    
    if result.get('success'):
        messages.success(request, result.get('message'))
    else:
        messages.error(request, result.get('message'))
    
    return redirect('view_cart')


def clear_cart(request):
    """Clear entire cart"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    result = CartServiceClient.clear_cart(customer_id)
    messages.success(request, result.get('message', 'Đã xóa giỏ hàng!'))
    
    return redirect('view_cart')


def checkout(request):
    """Checkout - calls cart-service which calls book-service to decrease stock"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    result = CartServiceClient.checkout(customer_id)
    
    if result.get('success'):
        messages.success(request, result.get('message'))
    else:
        messages.error(request, result.get('message'))
    
    return redirect('view_cart')
