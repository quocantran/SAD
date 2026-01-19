from django.db import models

from accounts.models import Customer
from books.models import Book

# Create your models here.
class Cart(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'carts'
    
    def __str__(self):
        return f"Cart {self.id} for {self.customer.email}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantity = models.IntegerField()

    class Meta:
        db_table = 'cart_items'
    
    def __str__(self):
        return f"{self.quantity} of {self.book.title} in Cart {self.cart.id}"