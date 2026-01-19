from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, F
from .models import Cart, CartItem
from books.models import Book
from accounts.models import Customer


def get_or_create_cart(customer_id):
    """Lấy hoặc tạo giỏ hàng cho customer"""
    customer = Customer.objects.get(id=customer_id)
    cart, created = Cart.objects.get_or_create(customer=customer)
    return cart


def get_cart_count(customer_id):
    """Đếm số lượng sản phẩm trong giỏ"""
    try:
        cart = Cart.objects.get(customer_id=customer_id)
        count = CartItem.objects.filter(cart=cart).aggregate(
            total=Sum('quantity')
        )['total'] or 0
        return count
    except Cart.DoesNotExist:
        return 0


def add_to_cart(request, book_id):
    """Thêm sách vào giỏ hàng"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    book = get_object_or_404(Book, id=book_id)
    quantity = int(request.POST.get('quantity', 1))
    
    # Kiểm tra số lượng tồn kho
    if quantity > book.stock:
        messages.error(request, f'Chỉ còn {book.stock} cuốn "{book.title}" trong kho!')
        return redirect('book_list')
    
    if quantity < 1:
        messages.error(request, 'Số lượng phải lớn hơn 0!')
        return redirect('book_list')
    
    # Lấy hoặc tạo giỏ hàng
    cart = get_or_create_cart(customer_id)
    
    # Kiểm tra sách đã có trong giỏ chưa
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        book=book,
        defaults={'quantity': quantity}
    )
    
    if not created:
        # Nếu đã có, cộng thêm số lượng
        new_quantity = cart_item.quantity + quantity
        if new_quantity > book.stock:
            messages.error(request, f'Không thể thêm. Tổng số lượng vượt quá tồn kho ({book.stock} cuốn)!')
            return redirect('book_list')
        cart_item.quantity = new_quantity
        cart_item.save()
        messages.success(request, f'Đã cập nhật "{book.title}" trong giỏ hàng ({cart_item.quantity} cuốn)')
    else:
        messages.success(request, f'Đã thêm "{book.title}" vào giỏ hàng!')
    
    # Redirect về trang trước đó
    next_url = request.POST.get('next', 'book_list')
    return redirect(next_url)


def view_cart(request):
    """Xem giỏ hàng"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    try:
        cart = Cart.objects.get(customer_id=customer_id)
        cart_items = CartItem.objects.filter(cart=cart).select_related('book')
        
        # Tính tổng tiền
        items_with_subtotal = []
        total = 0
        for item in cart_items:
            subtotal = item.book.price * item.quantity
            total += subtotal
            items_with_subtotal.append({
                'id': item.id,
                'book': item.book,
                'quantity': item.quantity,
                'subtotal': subtotal,
            })
    except Cart.DoesNotExist:
        items_with_subtotal = []
        total = 0
    
    context = {
        'cart_items': items_with_subtotal,
        'total': total,
        'item_count': len(items_with_subtotal),
        'customer_name': request.session.get('customer_name'),
    }
    return render(request, 'cart/cart.html', context)


def update_cart_item(request, item_id):
    """Cập nhật số lượng sản phẩm trong giỏ"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    cart_item = get_object_or_404(CartItem, id=item_id, cart__customer_id=customer_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'increase':
            if cart_item.quantity < cart_item.book.stock:
                cart_item.quantity += 1
                cart_item.save()
                messages.success(request, f'Đã tăng số lượng "{cart_item.book.title}"')
            else:
                messages.error(request, f'Đã đạt số lượng tối đa trong kho ({cart_item.book.stock} cuốn)')
        
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                messages.success(request, f'Đã giảm số lượng "{cart_item.book.title}"')
            else:
                cart_item.delete()
                messages.success(request, f'Đã xóa "{cart_item.book.title}" khỏi giỏ hàng')
        
        elif action == 'update':
            new_quantity = int(request.POST.get('quantity', 1))
            if new_quantity < 1:
                cart_item.delete()
                messages.success(request, f'Đã xóa "{cart_item.book.title}" khỏi giỏ hàng')
            elif new_quantity > cart_item.book.stock:
                messages.error(request, f'Chỉ còn {cart_item.book.stock} cuốn trong kho!')
            else:
                cart_item.quantity = new_quantity
                cart_item.save()
                messages.success(request, f'Đã cập nhật số lượng "{cart_item.book.title}"')
    
    return redirect('view_cart')


def remove_from_cart(request, item_id):
    """Xóa sản phẩm khỏi giỏ hàng"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    cart_item = get_object_or_404(CartItem, id=item_id, cart__customer_id=customer_id)
    book_title = cart_item.book.title
    cart_item.delete()
    
    messages.success(request, f'Đã xóa "{book_title}" khỏi giỏ hàng!')
    return redirect('view_cart')


def clear_cart(request):
    """Xóa toàn bộ giỏ hàng"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    try:
        cart = Cart.objects.get(customer_id=customer_id)
        CartItem.objects.filter(cart=cart).delete()
        messages.success(request, 'Đã xóa toàn bộ giỏ hàng!')
    except Cart.DoesNotExist:
        pass
    
    return redirect('view_cart')


def checkout(request):
    """Thanh toán đơn hàng"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    try:
        cart = Cart.objects.get(customer_id=customer_id)
        cart_items = CartItem.objects.filter(cart=cart).select_related('book')
        
        if not cart_items.exists():
            messages.error(request, 'Giỏ hàng trống!')
            return redirect('view_cart')
        
        # Kiểm tra tồn kho trước khi thanh toán
        for item in cart_items:
            if item.quantity > item.book.stock:
                messages.error(request, f'Sách "{item.book.title}" chỉ còn {item.book.stock} cuốn trong kho!')
                return redirect('view_cart')
        
        # Trừ tồn kho
        total = 0
        for item in cart_items:
            item.book.stock -= item.quantity
            item.book.save()
            total += item.book.price * item.quantity
        
        # Xóa giỏ hàng sau khi thanh toán
        cart_items.delete()
        
        messages.success(request, f'🎉 Thanh toán thành công! Tổng tiền: {total:,.0f}đ. Cảm ơn bạn đã mua hàng!')
        
    except Cart.DoesNotExist:
        messages.error(request, 'Giỏ hàng không tồn tại!')
    
    return redirect('view_cart')
