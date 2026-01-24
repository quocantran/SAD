"""
Shipping Model - Phương thức giao hàng
Attributes:
    - method_name: String
    - fee: Decimal
"""
from django.db import models


class Shipping(models.Model):
    """Model đại diện cho Phương thức giao hàng"""
    
    id = models.AutoField(primary_key=True)
    method_name = models.CharField(max_length=100, verbose_name='Phương thức')
    fee = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name='Phí vận chuyển')
    min_order_amount = models.DecimalField(
        max_digits=12, decimal_places=0, default=0, 
        verbose_name='Đơn hàng tối thiểu',
        help_text='Số tiền đơn hàng tối thiểu để áp dụng phương thức này (0 = không giới hạn)'
    )
    description = models.TextField(blank=True, verbose_name='Mô tả')
    is_active = models.BooleanField(default=True, verbose_name='Đang hoạt động')

    class Meta:
        db_table = 'shipping_methods'
        verbose_name = 'Phương thức giao hàng'
        verbose_name_plural = 'Phương thức giao hàng'

    def __str__(self):
        return f"{self.method_name} - {self.fee:,.0f}đ"
    
    def is_available_for_amount(self, amount):
        """Kiểm tra phương thức có khả dụng cho số tiền đơn hàng không"""
        if self.min_order_amount <= 0:
            return True
        return amount >= self.min_order_amount
