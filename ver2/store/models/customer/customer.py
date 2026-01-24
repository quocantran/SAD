"""
Customer Model - Theo thiết kế UML
Attributes:
    - id: String
    - name: String
    - email: String
    - password: String
"""
from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class Customer(models.Model):
    """Model đại diện cho Khách hàng trong hệ thống"""
    
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, verbose_name='Tên khách hàng')
    email = models.EmailField(unique=True, verbose_name='Email')
    password = models.CharField(max_length=255, verbose_name='Mật khẩu')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='Số điện thoại')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'customers'
        verbose_name = 'Khách hàng'
        verbose_name_plural = 'Khách hàng'

    def __str__(self):
        return self.name

    def set_password(self, raw_password):
        """Hash và lưu mật khẩu"""
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """Kiểm tra mật khẩu"""
        return check_password(raw_password, self.password)
