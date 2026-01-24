"""
Cart Model - Theo thiết kế UML
Attributes:
    - id: int
    - customer_id: int
    - created_at: TimeStamp
Methods:
    + addToCart()
"""
from django.db import models


class Cart(models.Model):
    """Model đại diện cho Giỏ hàng"""
    
    id = models.AutoField(primary_key=True)
    customer = models.OneToOneField(
        'store.Customer',
        on_delete=models.CASCADE,
        related_name='cart',
        verbose_name='Khách hàng'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'carts'
        verbose_name = 'Giỏ hàng'
        verbose_name_plural = 'Giỏ hàng'

    def __str__(self):
        return f"Giỏ hàng của {self.customer.name}"

    def add_to_cart(self, book, quantity=1):
        """Thêm sách vào giỏ hàng - theo thiết kế UML"""
        from store.models.order.cart_item import CartItem
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=self,
            book=book,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        return cart_item

    def get_total(self):
        """Tính tổng tiền giỏ hàng"""
        return sum(item.get_subtotal() for item in self.items.all())

    def get_item_count(self):
        """Đếm số lượng items trong giỏ"""
        return sum(item.quantity for item in self.items.all())

    def clear(self):
        """Xóa toàn bộ giỏ hàng"""
        self.items.all().delete()
