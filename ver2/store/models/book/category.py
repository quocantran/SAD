"""
Category Model - Theo thiết kế UML
Attributes:
    - type: String
"""
from django.db import models


class Category(models.Model):
    """Model đại diện cho Danh mục sách"""
    
    id = models.AutoField(primary_key=True)
    type = models.CharField(max_length=100, unique=True, verbose_name='Loại danh mục')
    description = models.TextField(blank=True, null=True, verbose_name='Mô tả')

    class Meta:
        db_table = 'categories'
        verbose_name = 'Danh mục'
        verbose_name_plural = 'Danh mục'

    def __str__(self):
        return self.type
