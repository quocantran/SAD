"""
Order Model - Đơn hàng
Attributes:
    - customer: FK to Customer
    - total_price: Decimal
    - shipping: FK to Shipping
    - payment_method: String
    - status: String
"""
from django.db import models


class Order(models.Model):
    """Model đại diện cho Đơn hàng"""
    
    STATUS_CHOICES = [
        ('pending', 'Chờ xác nhận'),
        ('confirmed', 'Đã xác nhận'),
        ('shipping', 'Đang giao hàng'),
        ('delivered', 'Đã giao hàng'),
        ('cancelled', 'Đã hủy'),
    ]
    
    PAYMENT_CHOICES = [
        ('cod', 'Thanh toán khi nhận hàng (COD)'),
        ('bank_transfer', 'Chuyển khoản ngân hàng'),
        ('credit_card', 'Thẻ tín dụng'),
        ('e_wallet', 'Ví điện tử'),
    ]
    
    id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(
        'store.Customer',
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='Khách hàng'
    )
    shipping = models.ForeignKey(
        'store.Shipping',
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='Phương thức giao hàng'
    )
    shipping_address = models.TextField(verbose_name='Địa chỉ giao hàng')
    payment_method = models.CharField(
        max_length=20, 
        choices=PAYMENT_CHOICES, 
        default='cod',
        verbose_name='Phương thức thanh toán'
    )
    subtotal = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name='Tạm tính')
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name='Phí vận chuyển')
    total_price = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name='Tổng tiền')
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        verbose_name='Trạng thái'
    )
    note = models.TextField(blank=True, verbose_name='Ghi chú')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Ngày đặt')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Cập nhật lần cuối')

    class Meta:
        db_table = 'orders'
        verbose_name = 'Đơn hàng'
        verbose_name_plural = 'Đơn hàng'
        ordering = ['-created_at']

    def __str__(self):
        return f"Đơn hàng #{self.id} - {self.customer.name}"

    def get_status_display_class(self):
        """Trả về class CSS cho status badge"""
        status_classes = {
            'pending': 'warning',
            'confirmed': 'info',
            'shipping': 'primary',
            'delivered': 'success',
            'cancelled': 'danger',
        }
        return status_classes.get(self.status, 'secondary')
