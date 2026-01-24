"""
Book Model - Theo thiết kế UML
Attributes:
    - id: int
    - title: String
    - author: String
    - stock: int
    - price: float
Methods:
    + updateBook()
"""
from django.db import models


class Book(models.Model):
    """Model đại diện cho Sách trong hệ thống"""
    
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255, verbose_name='Tên sách')
    author = models.CharField(max_length=255, verbose_name='Tác giả')
    stock = models.IntegerField(default=0, verbose_name='Số lượng tồn kho')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Giá')
    description = models.TextField(blank=True, null=True, verbose_name='Mô tả')
    category = models.ForeignKey(
        'store.Category',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='books',
        verbose_name='Danh mục'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'books'
        ordering = ['-created_at']
        verbose_name = 'Sách'
        verbose_name_plural = 'Sách'

    def __str__(self):
        return self.title

    def update_book(self, **kwargs):
        """Cập nhật thông tin sách - theo thiết kế UML"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.save()
        return self

    def decrease_stock(self, quantity):
        """Giảm số lượng tồn kho"""
        if self.stock >= quantity:
            self.stock -= quantity
            self.save()
            return True
        return False

    def increase_stock(self, quantity):
        """Tăng số lượng tồn kho (nhập sách)"""
        self.stock += quantity
        self.save()
        return True
