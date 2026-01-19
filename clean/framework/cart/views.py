"""
Cart Views - Controllers that use Use Cases
"""
from django.shortcuts import render, redirect
from django.contrib import messages

from usecases.cart_usecases import (
    AddToCartUseCase,
    AddToCartInput,
    ViewCartUseCase,
    UpdateCartItemUseCase,
    UpdateCartItemInput,
    RemoveFromCartUseCase,
    ClearCartUseCase,
    CheckoutUseCase
)
from infrastructure.repositories import (
    DjangoCartRepository,
    DjangoCartItemRepository,
    DjangoBookRepository
)


def get_repos():
    return (
        DjangoCartRepository(),
        DjangoCartItemRepository(),
        DjangoBookRepository()
    )


def add_to_cart(request, book_id):
    """Add book to cart"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    cart_repo, cart_item_repo, book_repo = get_repos()
    
    use_case = AddToCartUseCase(
        cart_repo=cart_repo,
        cart_item_repo=cart_item_repo,
        book_repo=book_repo
    )
    
    quantity = int(request.POST.get('quantity', 1))
    
    input_data = AddToCartInput(
        customer_id=customer_id,
        book_id=book_id,
        quantity=quantity
    )
    
    result = use_case.execute(input_data)
    
    if result.success:
        messages.success(request, result.message)
    else:
        messages.error(request, result.message)
    
    next_url = request.POST.get('next', 'book_list')
    return redirect(next_url)


def view_cart(request):
    """View cart contents"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    cart_repo, cart_item_repo, book_repo = get_repos()
    
    use_case = ViewCartUseCase(
        cart_repo=cart_repo,
        cart_item_repo=cart_item_repo,
        book_repo=book_repo
    )
    
    result = use_case.execute(customer_id)
    
    context = {
        'cart_items': result.items,
        'total': result.total,
        'item_count': result.item_count,
        'customer_name': request.session.get('customer_name'),
    }
    return render(request, 'cart/cart.html', context)


def update_cart_item(request, item_id):
    """Update cart item quantity"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    if request.method == 'POST':
        cart_repo, cart_item_repo, book_repo = get_repos()
        
        use_case = UpdateCartItemUseCase(
            cart_repo=cart_repo,
            cart_item_repo=cart_item_repo,
            book_repo=book_repo
        )
        
        action = request.POST.get('action', '')
        quantity = int(request.POST.get('quantity', 0))
        
        input_data = UpdateCartItemInput(
            customer_id=customer_id,
            item_id=item_id,
            action=action,
            quantity=quantity
        )
        
        result = use_case.execute(input_data)
        
        if result.success:
            messages.success(request, result.message)
        else:
            messages.error(request, result.message)
    
    return redirect('view_cart')


def remove_from_cart(request, item_id):
    """Remove item from cart"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    cart_repo, cart_item_repo, book_repo = get_repos()
    
    use_case = RemoveFromCartUseCase(
        cart_repo=cart_repo,
        cart_item_repo=cart_item_repo,
        book_repo=book_repo
    )
    
    result = use_case.execute(customer_id, item_id)
    
    if result.success:
        messages.success(request, result.message)
    else:
        messages.error(request, result.message)
    
    return redirect('view_cart')


def clear_cart(request):
    """Clear entire cart"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    cart_repo, cart_item_repo, _ = get_repos()
    
    use_case = ClearCartUseCase(
        cart_repo=cart_repo,
        cart_item_repo=cart_item_repo
    )
    
    result = use_case.execute(customer_id)
    messages.success(request, result.message)
    
    return redirect('view_cart')


def checkout(request):
    """Checkout - decrease stock and clear cart"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    cart_repo, cart_item_repo, book_repo = get_repos()
    
    use_case = CheckoutUseCase(
        cart_repo=cart_repo,
        cart_item_repo=cart_item_repo,
        book_repo=book_repo
    )
    
    result = use_case.execute(customer_id)
    
    if result.success:
        messages.success(request, result.message)
    else:
        messages.error(request, result.message)
    
    return redirect('view_cart')
