"""
Cart Context Processor - Provides cart count for navbar
"""
from usecases.cart_usecases import GetCartCountUseCase
from infrastructure.repositories import DjangoCartRepository, DjangoCartItemRepository


def cart_context(request):
    """Add cart count to template context"""
    cart_count = 0
    customer_id = request.session.get('customer_id')
    
    if customer_id:
        try:
            use_case = GetCartCountUseCase(
                cart_repo=DjangoCartRepository(),
                cart_item_repo=DjangoCartItemRepository()
            )
            cart_count = use_case.execute(customer_id)
        except:
            cart_count = 0
    
    return {'cart_count': cart_count}
