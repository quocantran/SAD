from django.db import models
from framework.accounts.models import CustomerModel
from framework.books.models import BookModel


class CartModel(models.Model):
    """Django ORM model for Cart"""
    customer = models.ForeignKey(CustomerModel, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'carts'

    def __str__(self):
        return f"Cart {self.id} for {self.customer.email}"


class CartItemModel(models.Model):
    """Django ORM model for CartItem"""
    cart = models.ForeignKey(CartModel, on_delete=models.CASCADE)
    book = models.ForeignKey(BookModel, on_delete=models.CASCADE)
    quantity = models.IntegerField()

    class Meta:
        db_table = 'cart_items'

    def __str__(self):
        return f"{self.quantity} of {self.book.title} in Cart {self.cart.id}"
