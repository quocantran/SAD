"""
Address Model - Theo thiết kế UML
Attributes:
    - num: String
    - street: String
    - city: String
"""
from django.db import models


class Address(models.Model):
    """Model đại diện cho Địa chỉ của khách hàng"""
    
    id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(
        'store.Customer',
        on_delete=models.CASCADE,
        related_name='addresses',
        verbose_name='Khách hàng'
    )
    num = models.CharField(max_length=20, verbose_name='Số nhà')
    street = models.CharField(max_length=255, verbose_name='Đường')
    city = models.CharField(max_length=100, verbose_name='Thành phố')
    is_default = models.BooleanField(default=False, verbose_name='Địa chỉ mặc định')

    class Meta:
        db_table = 'addresses'
        verbose_name = 'Địa chỉ'
        verbose_name_plural = 'Địa chỉ'

    def __str__(self):
        return f"{self.num} {self.street}, {self.city}"

    def get_full_address(self):
        """Trả về địa chỉ đầy đủ"""
        return f"{self.num} {self.street}, {self.city}"
