def cart_context(request):
    """Context processor for cart item count"""
    from store.controllers.cart.cart_dao import CartDAO
    
    cart_count = 0
    if request.session.get('customer_id'):
        try:
            cart_dao = CartDAO()
            cart_items = cart_dao.get_cart_items(request.session['customer_id'])
            cart_count = sum(item.quantity for item in cart_items)
        except:
            pass
    return {'cart_count': cart_count}
