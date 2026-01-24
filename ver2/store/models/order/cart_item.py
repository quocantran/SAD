"""
CartItem Model - Theo thiết kế UML
Attributes:
    - id: int
    - cart_id: int
    - book_id: int
    - quantity: int
"""
from django.db import models


class CartItem(models.Model):
    """Model đại diện cho Item trong giỏ hàng"""
    
    id = models.AutoField(primary_key=True)
    cart = models.ForeignKey(
        'store.Cart',
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Giỏ hàng'
    )
    book = models.ForeignKey(
        'store.Book',
        on_delete=models.CASCADE,
        related_name='cart_items',
        verbose_name='Sách'
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name='Số lượng')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cart_items'
        unique_together = ('cart', 'book')
        verbose_name = 'Item giỏ hàng'
        verbose_name_plural = 'Items giỏ hàng'

    def __str__(self):
        return f"{self.book.title} x {self.quantity}"

    def get_subtotal(self):
        """Tính tiền cho item này"""
        return self.book.price * self.quantity
