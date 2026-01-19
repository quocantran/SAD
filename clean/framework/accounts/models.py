from django.db import models


class CustomerModel(models.Model):
    """Django ORM model for Customer"""
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return self.email
