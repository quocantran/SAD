"""
Staff Model - Nhân viên quản lý kho sách
Attributes:
    - id: int
    - name: String
    - email: String
    - password: String
    - role: String
"""
from django.db import models
from django.contrib.auth.hashers import make_password, check_password


class Staff(models.Model):
    """Model đại diện cho Nhân viên trong hệ thống"""
    
    ROLE_CHOICES = [
        ('admin', 'Quản trị viên'),
        ('warehouse', 'Nhân viên kho'),
        ('sales', 'Nhân viên bán hàng'),
    ]
    
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, verbose_name='Tên nhân viên')
    email = models.EmailField(unique=True, verbose_name='Email')
    password = models.CharField(max_length=255, verbose_name='Mật khẩu')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='warehouse', verbose_name='Vai trò')
    is_active = models.BooleanField(default=True, verbose_name='Đang hoạt động')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'staff'
        verbose_name = 'Nhân viên'
        verbose_name_plural = 'Nhân viên'

    def __str__(self):
        return f"{self.name} ({self.get_role_display()})"

    def set_password(self, raw_password):
        """Hash và lưu mật khẩu"""
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """Kiểm tra mật khẩu"""
        return check_password(raw_password, self.password)
