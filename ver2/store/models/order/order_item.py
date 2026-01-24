"""
OrderItem Model - Chi tiết đơn hàng
"""
from django.db import models


class OrderItem(models.Model):
    """Model đại diện cho Chi tiết đơn hàng"""
    
    id = models.AutoField(primary_key=True)
    order = models.ForeignKey(
        'store.Order',
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Đơn hàng'
    )
    book = models.ForeignKey(
        'store.Book',
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Sách'
    )
    book_title = models.CharField(max_length=255, verbose_name='Tên sách')  # Lưu lại tên sách
    quantity = models.PositiveIntegerField(default=1, verbose_name='Số lượng')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='Đơn giá')  # Giá tại thời điểm đặt

    class Meta:
        db_table = 'order_items'
        verbose_name = 'Chi tiết đơn hàng'
        verbose_name_plural = 'Chi tiết đơn hàng'

    def __str__(self):
        return f"{self.book_title} x{self.quantity}"

    def get_subtotal(self):
        """Tính thành tiền"""
        return self.price * self.quantity
