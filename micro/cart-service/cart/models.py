from django.db import models


class Cart(models.Model):
    customer_id = models.IntegerField(unique=True)  # Reference to customer-service
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'carts'

    def __str__(self):
        return f"Cart for customer {self.customer_id}"


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book_id = models.IntegerField()  # Reference to book-service
    quantity = models.IntegerField()

    class Meta:
        db_table = 'cart_items'

    def __str__(self):
        return f"{self.quantity} of book {self.book_id} in Cart {self.cart.id}"
