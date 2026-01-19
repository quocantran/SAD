"""
Cart Use Cases - Application business logic for cart operations
"""

from typing import List, Optional
from dataclasses import dataclass
from domain.entities import Cart, CartItem, Book
from domain.exceptions import (
    BookNotFoundException,
    InsufficientStockException,
    CartItemNotFoundException
)
from interfaces.repositories import (
    CartRepositoryInterface,
    CartItemRepositoryInterface,
    BookRepositoryInterface
)


@dataclass
class AddToCartInput:
    customer_id: int
    book_id: int
    quantity: int


@dataclass
class AddToCartOutput:
    success: bool
    message: str


@dataclass
class CartItemDisplay:
    id: int
    book: Book
    quantity: int
    subtotal: float


@dataclass
class ViewCartOutput:
    items: List[CartItemDisplay]
    total: float
    item_count: int


@dataclass
class UpdateCartItemInput:
    customer_id: int
    item_id: int
    action: str  # 'increase', 'decrease', 'update'
    quantity: int = 0


@dataclass
class UpdateCartItemOutput:
    success: bool
    message: str


class AddToCartUseCase:
    """Use case for adding book to cart"""
    
    def __init__(
        self,
        cart_repo: CartRepositoryInterface,
        cart_item_repo: CartItemRepositoryInterface,
        book_repo: BookRepositoryInterface
    ):
        self.cart_repo = cart_repo
        self.cart_item_repo = cart_item_repo
        self.book_repo = book_repo
    
    def execute(self, input_data: AddToCartInput) -> AddToCartOutput:
        # Get book
        book = self.book_repo.get_by_id(input_data.book_id)
        if not book:
            return AddToCartOutput(
                success=False,
                message="Sách không tồn tại!"
            )
        
        # Validate quantity
        if input_data.quantity < 1:
            return AddToCartOutput(
                success=False,
                message="Số lượng phải lớn hơn 0!"
            )
        
        if input_data.quantity > book.stock:
            return AddToCartOutput(
                success=False,
                message=f'Chỉ còn {book.stock} cuốn "{book.title}" trong kho!'
            )
        
        # Get or create cart
        cart = self.cart_repo.get_or_create(input_data.customer_id)
        
        # Check if book already in cart
        existing_item = self.cart_item_repo.get_by_cart_and_book(
            cart.id, input_data.book_id
        )
        
        if existing_item:
            # Update quantity
            new_quantity = existing_item.quantity + input_data.quantity
            if new_quantity > book.stock:
                return AddToCartOutput(
                    success=False,
                    message=f'Không thể thêm. Tổng số lượng vượt quá tồn kho ({book.stock} cuốn)!'
                )
            existing_item.quantity = new_quantity
            self.cart_item_repo.update(existing_item)
            return AddToCartOutput(
                success=True,
                message=f'Đã cập nhật "{book.title}" trong giỏ hàng ({existing_item.quantity} cuốn)'
            )
        else:
            # Create new cart item
            cart_item = CartItem(
                cart_id=cart.id,
                book_id=input_data.book_id,
                quantity=input_data.quantity
            )
            self.cart_item_repo.create(cart_item)
            return AddToCartOutput(
                success=True,
                message=f'Đã thêm "{book.title}" vào giỏ hàng!'
            )


class ViewCartUseCase:
    """Use case for viewing cart"""
    
    def __init__(
        self,
        cart_repo: CartRepositoryInterface,
        cart_item_repo: CartItemRepositoryInterface,
        book_repo: BookRepositoryInterface
    ):
        self.cart_repo = cart_repo
        self.cart_item_repo = cart_item_repo
        self.book_repo = book_repo
    
    def execute(self, customer_id: int) -> ViewCartOutput:
        cart = self.cart_repo.get_by_customer_id(customer_id)
        
        if not cart:
            return ViewCartOutput(items=[], total=0.0, item_count=0)
        
        cart_items = self.cart_item_repo.get_by_cart_id(cart.id)
        
        items = []
        total = 0.0
        
        for item in cart_items:
            book = self.book_repo.get_by_id(item.book_id)
            if book:
                subtotal = book.price * item.quantity
                total += subtotal
                items.append(CartItemDisplay(
                    id=item.id,
                    book=book,
                    quantity=item.quantity,
                    subtotal=subtotal
                ))
        
        return ViewCartOutput(
            items=items,
            total=total,
            item_count=len(items)
        )


class UpdateCartItemUseCase:
    """Use case for updating cart item"""
    
    def __init__(
        self,
        cart_repo: CartRepositoryInterface,
        cart_item_repo: CartItemRepositoryInterface,
        book_repo: BookRepositoryInterface
    ):
        self.cart_repo = cart_repo
        self.cart_item_repo = cart_item_repo
        self.book_repo = book_repo
    
    def execute(self, input_data: UpdateCartItemInput) -> UpdateCartItemOutput:
        # Get cart item and verify ownership
        cart_item = self.cart_item_repo.get_by_id(input_data.item_id)
        if not cart_item:
            return UpdateCartItemOutput(
                success=False,
                message="Sản phẩm không tồn tại trong giỏ hàng!"
            )
        
        # Verify cart belongs to customer
        cart = self.cart_repo.get_by_customer_id(input_data.customer_id)
        if not cart or cart.id != cart_item.cart_id:
            return UpdateCartItemOutput(
                success=False,
                message="Không có quyền thao tác!"
            )
        
        # Get book for stock check
        book = self.book_repo.get_by_id(cart_item.book_id)
        if not book:
            return UpdateCartItemOutput(
                success=False,
                message="Sách không còn tồn tại!"
            )
        
        if input_data.action == 'increase':
            if cart_item.quantity < book.stock:
                cart_item.quantity += 1
                self.cart_item_repo.update(cart_item)
                return UpdateCartItemOutput(
                    success=True,
                    message=f'Đã tăng số lượng "{book.title}"'
                )
            else:
                return UpdateCartItemOutput(
                    success=False,
                    message=f'Đã đạt số lượng tối đa trong kho ({book.stock} cuốn)'
                )
        
        elif input_data.action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                self.cart_item_repo.update(cart_item)
                return UpdateCartItemOutput(
                    success=True,
                    message=f'Đã giảm số lượng "{book.title}"'
                )
            else:
                self.cart_item_repo.delete(cart_item.id)
                return UpdateCartItemOutput(
                    success=True,
                    message=f'Đã xóa "{book.title}" khỏi giỏ hàng'
                )
        
        elif input_data.action == 'update':
            if input_data.quantity < 1:
                self.cart_item_repo.delete(cart_item.id)
                return UpdateCartItemOutput(
                    success=True,
                    message=f'Đã xóa "{book.title}" khỏi giỏ hàng'
                )
            elif input_data.quantity > book.stock:
                return UpdateCartItemOutput(
                    success=False,
                    message=f'Chỉ còn {book.stock} cuốn trong kho!'
                )
            else:
                cart_item.quantity = input_data.quantity
                self.cart_item_repo.update(cart_item)
                return UpdateCartItemOutput(
                    success=True,
                    message=f'Đã cập nhật số lượng "{book.title}"'
                )
        
        return UpdateCartItemOutput(
            success=False,
            message="Hành động không hợp lệ!"
        )


class RemoveFromCartUseCase:
    """Use case for removing item from cart"""
    
    def __init__(
        self,
        cart_repo: CartRepositoryInterface,
        cart_item_repo: CartItemRepositoryInterface,
        book_repo: BookRepositoryInterface
    ):
        self.cart_repo = cart_repo
        self.cart_item_repo = cart_item_repo
        self.book_repo = book_repo
    
    def execute(self, customer_id: int, item_id: int) -> UpdateCartItemOutput:
        # Get cart item
        cart_item = self.cart_item_repo.get_by_id(item_id)
        if not cart_item:
            return UpdateCartItemOutput(
                success=False,
                message="Sản phẩm không tồn tại trong giỏ hàng!"
            )
        
        # Verify cart belongs to customer
        cart = self.cart_repo.get_by_customer_id(customer_id)
        if not cart or cart.id != cart_item.cart_id:
            return UpdateCartItemOutput(
                success=False,
                message="Không có quyền thao tác!"
            )
        
        # Get book name for message
        book = self.book_repo.get_by_id(cart_item.book_id)
        book_title = book.title if book else "Sản phẩm"
        
        self.cart_item_repo.delete(item_id)
        return UpdateCartItemOutput(
            success=True,
            message=f'Đã xóa "{book_title}" khỏi giỏ hàng!'
        )


class ClearCartUseCase:
    """Use case for clearing entire cart"""
    
    def __init__(
        self,
        cart_repo: CartRepositoryInterface,
        cart_item_repo: CartItemRepositoryInterface
    ):
        self.cart_repo = cart_repo
        self.cart_item_repo = cart_item_repo
    
    def execute(self, customer_id: int) -> UpdateCartItemOutput:
        cart = self.cart_repo.get_by_customer_id(customer_id)
        if cart:
            self.cart_item_repo.delete_by_cart_id(cart.id)
        
        return UpdateCartItemOutput(
            success=True,
            message='Đã xóa toàn bộ giỏ hàng!'
        )


class GetCartCountUseCase:
    """Use case for getting cart item count"""
    
    def __init__(
        self,
        cart_repo: CartRepositoryInterface,
        cart_item_repo: CartItemRepositoryInterface
    ):
        self.cart_repo = cart_repo
        self.cart_item_repo = cart_item_repo
    
    def execute(self, customer_id: int) -> int:
        cart = self.cart_repo.get_by_customer_id(customer_id)
        if not cart:
            return 0
        return self.cart_item_repo.get_cart_count(cart.id)


@dataclass
class CheckoutOutput:
    success: bool
    message: str
    total: float = 0.0


class CheckoutUseCase:
    """Use case for checkout - decrease book stock and clear cart"""
    
    def __init__(
        self,
        cart_repo: CartRepositoryInterface,
        cart_item_repo: CartItemRepositoryInterface,
        book_repo: BookRepositoryInterface
    ):
        self.cart_repo = cart_repo
        self.cart_item_repo = cart_item_repo
        self.book_repo = book_repo
    
    def execute(self, customer_id: int) -> CheckoutOutput:
        cart = self.cart_repo.get_by_customer_id(customer_id)
        
        if not cart:
            return CheckoutOutput(
                success=False,
                message='Giỏ hàng không tồn tại!'
            )
        
        cart_items = self.cart_item_repo.get_by_cart_id(cart.id)
        
        if not cart_items:
            return CheckoutOutput(
                success=False,
                message='Giỏ hàng trống!'
            )
        
        # Validate stock for all items
        for item in cart_items:
            book = self.book_repo.get_by_id(item.book_id)
            if not book:
                return CheckoutOutput(
                    success=False,
                    message=f'Sách không tồn tại!'
                )
            if item.quantity > book.stock:
                return CheckoutOutput(
                    success=False,
                    message=f'Sách "{book.title}" chỉ còn {book.stock} cuốn trong kho!'
                )
        
        # Decrease stock and calculate total
        total = 0.0
        for item in cart_items:
            book = self.book_repo.get_by_id(item.book_id)
            book.stock -= item.quantity
            self.book_repo.update_stock(book.id, book.stock)
            total += book.price * item.quantity
        
        # Clear cart
        self.cart_item_repo.delete_by_cart_id(cart.id)
        
        return CheckoutOutput(
            success=True,
            message=f'🎉 Thanh toán thành công! Tổng tiền: {total:,.0f}đ. Cảm ơn bạn đã mua hàng!',
            total=total
        )
