"""
Cart Context Processor - Provides cart count for navbar
"""
from .services import CartServiceClient


def cart_context(request):
    """Add cart count to template context"""
    cart_count = 0
    customer_id = request.session.get('customer_id')
    
    if customer_id:
        try:
            cart_count = CartServiceClient.get_cart_count(customer_id)
        except:
            cart_count = 0
    
    return {'cart_count': cart_count}
