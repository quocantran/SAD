from .models import Cart, CartItem
from django.db.models import Sum


def cart_context(request):
    """Context processor để hiển thị số lượng sản phẩm trong giỏ hàng trên navbar"""
    cart_count = 0
    customer_id = request.session.get('customer_id')
    
    if customer_id:
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            cart_count = CartItem.objects.filter(cart=cart).aggregate(
                total=Sum('quantity')
            )['total'] or 0
        except Cart.DoesNotExist:
            cart_count = 0
    
    return {'cart_count': cart_count}
