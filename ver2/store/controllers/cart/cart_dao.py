"""
CartDAO - Data Access Object cho Cart (Giỏ hàng)
Xử lý các thao tác CRUD với giỏ hàng
"""
from typing import List, Optional
from store.models.order.cart import Cart
from store.models.order.cart_item import CartItem
from store.models.customer.customer import Customer
from store.models.book.book import Book


class CartDAO:
    """
    CartDAO - Lớp truy cập dữ liệu cho Cart
    Thực hiện các thao tác CRUD với giỏ hàng
    """

    def get_or_create_cart(self, customer_id: int) -> Optional[Cart]:
        """Lấy hoặc tạo giỏ hàng cho khách hàng"""
        try:
            customer = Customer.objects.get(id=customer_id)
            cart, created = Cart.objects.get_or_create(customer=customer)
            return cart
        except Customer.DoesNotExist:
            return None

    def get_cart_items(self, customer_id: int) -> List[CartItem]:
        """Lấy các items trong giỏ hàng của khách"""
        cart = self.get_or_create_cart(customer_id)
        if cart:
            return list(cart.items.select_related('book').all())
        return []

    def add_to_cart(self, customer_id: int, book_id: int, quantity: int = 1) -> Optional[CartItem]:
        """Thêm sách vào giỏ hàng"""
        cart = self.get_or_create_cart(customer_id)
        if not cart:
            return None
        
        try:
            book = Book.objects.get(id=book_id)
            return cart.add_to_cart(book, quantity)
        except Book.DoesNotExist:
            return None

    def update_cart_item(self, customer_id: int, book_id: int, quantity: int) -> Optional[CartItem]:
        """Cập nhật số lượng item trong giỏ"""
        cart = self.get_or_create_cart(customer_id)
        if not cart:
            return None
        
        try:
            cart_item = CartItem.objects.get(cart=cart, book_id=book_id)
            if quantity <= 0:
                cart_item.delete()
                return None
            cart_item.quantity = quantity
            cart_item.save()
            return cart_item
        except CartItem.DoesNotExist:
            return None

    def remove_from_cart(self, customer_id: int, book_id: int) -> bool:
        """Xóa sách khỏi giỏ hàng"""
        cart = self.get_or_create_cart(customer_id)
        if not cart:
            return False
        
        try:
            cart_item = CartItem.objects.get(cart=cart, book_id=book_id)
            cart_item.delete()
            return True
        except CartItem.DoesNotExist:
            return False

    def get_cart_total(self, customer_id: int) -> float:
        """Tính tổng tiền giỏ hàng"""
        cart = self.get_or_create_cart(customer_id)
        if cart:
            return float(cart.get_total())
        return 0.0

    def clear_cart(self, customer_id: int) -> bool:
        """Xóa toàn bộ giỏ hàng"""
        cart = self.get_or_create_cart(customer_id)
        if cart:
            cart.clear()
            return True
        return False
