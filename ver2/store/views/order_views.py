"""
Order Views - Xử lý các request liên quan đến giỏ hàng và đơn hàng
Sử dụng CartDAO cho giỏ hàng và OrderDAO cho đơn hàng
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from store.controllers.cart.cart_dao import CartDAO
from store.controllers.order.order_dao import OrderDAO
from store.controllers.customer.customer_dao import CustomerDAO
from store.models.order.order import Order

ITEMS_PER_PAGE = 5


def login_required(view_func):
    """Decorator kiểm tra đăng nhập khách hàng"""
    def wrapper(request, *args, **kwargs):
        if not request.session.get('customer_id'):
            messages.warning(request, 'Vui lòng đăng nhập để tiếp tục')
            return redirect('customers:login')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def view_cart(request):
    """Xem giỏ hàng"""
    customer_id = request.session.get('customer_id')
    cart_dao = CartDAO()
    
    cart_items = cart_dao.get_cart_items(customer_id)
    total = cart_dao.get_cart_total(customer_id)
    
    return render(request, 'orders/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required
def add_to_cart(request, book_id):
    """Thêm sách vào giỏ hàng"""
    customer_id = request.session.get('customer_id')
    cart_dao = CartDAO()
    
    quantity = int(request.POST.get('quantity', 1))
    cart_item = cart_dao.add_to_cart(customer_id, book_id, quantity)
    
    if cart_item:
        messages.success(request, f'Đã thêm "{cart_item.book.title}" vào giỏ hàng')
    else:
        messages.error(request, 'Không thể thêm sách vào giỏ hàng')
    
    # Redirect về trang trước hoặc trang sách
    next_url = request.POST.get('next', request.META.get('HTTP_REFERER', '/books/'))
    return redirect(next_url)


@login_required
def update_cart(request, book_id):
    """Cập nhật số lượng sách trong giỏ"""
    if request.method == 'POST':
        customer_id = request.session.get('customer_id')
        quantity = int(request.POST.get('quantity', 1))
        
        cart_dao = CartDAO()
        cart_dao.update_cart_item(customer_id, book_id, quantity)
        
        messages.success(request, 'Đã cập nhật giỏ hàng')
    
    return redirect('orders:view_cart')


@login_required
def remove_from_cart(request, book_id):
    """Xóa sách khỏi giỏ hàng"""
    customer_id = request.session.get('customer_id')
    cart_dao = CartDAO()
    
    if cart_dao.remove_from_cart(customer_id, book_id):
        messages.success(request, 'Đã xóa sách khỏi giỏ hàng')
    else:
        messages.error(request, 'Không thể xóa sách khỏi giỏ hàng')
    
    return redirect('orders:view_cart')


@login_required
def checkout(request):
    """Trang thanh toán - chọn shipping và payment"""
    customer_id = request.session.get('customer_id')
    cart_dao = CartDAO()
    order_dao = OrderDAO()
    customer_dao = CustomerDAO()
    
    # Kiểm tra giỏ hàng
    cart_items = cart_dao.get_cart_items(customer_id)
    if not cart_items:
        messages.warning(request, 'Giỏ hàng trống')
        return redirect('orders:view_cart')
    
    cart_total = cart_dao.get_cart_total(customer_id)
    shipping_methods = order_dao.get_all_shipping_methods()
    addresses = customer_dao.get_addresses(customer_id)
    default_address = customer_dao.get_default_address(customer_id)
    
    if request.method == 'POST':
        shipping_id = request.POST.get('shipping_id')
        payment_method = request.POST.get('payment_method', 'cod')
        address_id = request.POST.get('address_id')
        custom_address = request.POST.get('custom_address', '')
        note = request.POST.get('note', '')
        
        # Xác định địa chỉ giao hàng
        if address_id:
            address = customer_dao.get_address_by_id(int(address_id), customer_id)
            shipping_address = address.get_full_address() if address else custom_address
        else:
            shipping_address = custom_address
        
        if not shipping_address:
            messages.error(request, 'Vui lòng chọn hoặc nhập địa chỉ giao hàng')
            return render(request, 'orders/checkout.html', {
                'cart_items': cart_items,
                'cart_total': cart_total,
                'shipping_methods': shipping_methods,
                'addresses': addresses,
                'payment_methods': Order.PAYMENT_CHOICES
            })
        
        result = order_dao.checkout(
            customer_id=customer_id,
            shipping_id=int(shipping_id) if shipping_id else None,
            shipping_address=shipping_address,
            payment_method=payment_method,
            note=note
        )
        
        if result['success']:
            messages.success(request, result['message'])
            return redirect('orders:order_detail', order_id=result['order'].id)
        else:
            messages.error(request, result['message'])
    
    return render(request, 'orders/checkout.html', {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'shipping_methods': shipping_methods,
        'addresses': addresses,
        'default_address': default_address,
        'payment_methods': Order.PAYMENT_CHOICES
    })


@login_required
def order_list(request):
    """Danh sách đơn hàng của khách"""
    customer_id = request.session.get('customer_id')
    order_dao = OrderDAO()
    
    orders = order_dao.get_customer_orders(customer_id)
    
    # Phân trang
    paginator = Paginator(orders, ITEMS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'orders/order_list.html', {
        'orders': page_obj,
        'page_obj': page_obj
    })


@login_required
def order_detail(request, order_id):
    """Chi tiết đơn hàng"""
    customer_id = request.session.get('customer_id')
    order_dao = OrderDAO()
    
    order = order_dao.get_order_by_id(order_id)
    
    # Kiểm tra đơn hàng thuộc về khách này
    if not order or order.customer_id != customer_id:
        messages.error(request, 'Không tìm thấy đơn hàng')
        return redirect('orders:order_list')
    
    return render(request, 'orders/order_detail.html', {
        'order': order
    })


@login_required
def cancel_order(request, order_id):
    """Hủy đơn hàng"""
    if request.method == 'POST':
        customer_id = request.session.get('customer_id')
        order_dao = OrderDAO()
        
        result = order_dao.cancel_order(order_id, customer_id)
        
        if result['success']:
            messages.success(request, result['message'])
        else:
            messages.error(request, result['message'])
    
    return redirect('orders:order_detail', order_id=order_id)
