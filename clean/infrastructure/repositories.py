"""
Django ORM Repository Implementations
These implement the repository interfaces using Django ORM
"""

from typing import List, Optional
from django.db.models import Sum

from domain.entities import Customer, Book, Cart, CartItem
from interfaces.repositories import (
    CustomerRepositoryInterface,
    BookRepositoryInterface,
    CartRepositoryInterface,
    CartItemRepositoryInterface
)

# Import Django models
from framework.accounts.models import CustomerModel
from framework.books.models import BookModel
from framework.cart.models import CartModel, CartItemModel


class DjangoCustomerRepository(CustomerRepositoryInterface):
    """Django ORM implementation of CustomerRepository"""
    
    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        try:
            model = CustomerModel.objects.get(id=customer_id)
            return self._to_entity(model)
        except CustomerModel.DoesNotExist:
            return None
    
    def get_by_email(self, email: str) -> Optional[Customer]:
        try:
            model = CustomerModel.objects.get(email=email)
            return self._to_entity(model)
        except CustomerModel.DoesNotExist:
            return None
    
    def create(self, customer: Customer) -> Customer:
        model = CustomerModel.objects.create(
            name=customer.name,
            email=customer.email,
            password=customer.password
        )
        return self._to_entity(model)
    
    def exists_by_email(self, email: str) -> bool:
        return CustomerModel.objects.filter(email=email).exists()
    
    def _to_entity(self, model: CustomerModel) -> Customer:
        return Customer(
            id=model.id,
            name=model.name,
            email=model.email,
            password=model.password
        )


class DjangoBookRepository(BookRepositoryInterface):
    """Django ORM implementation of BookRepository"""
    
    def get_all(self) -> List[Book]:
        models = BookModel.objects.all()
        return [self._to_entity(m) for m in models]
    
    def get_by_id(self, book_id: int) -> Optional[Book]:
        try:
            model = BookModel.objects.get(id=book_id)
            return self._to_entity(model)
        except BookModel.DoesNotExist:
            return None
    
    def search(self, query: str) -> List[Book]:
        models = BookModel.objects.filter(
            title__icontains=query
        ) | BookModel.objects.filter(
            author__icontains=query
        )
        return [self._to_entity(m) for m in models]
    
    def update_stock(self, book_id: int, quantity: int) -> bool:
        try:
            book = BookModel.objects.get(id=book_id)
            book.stock = quantity
            book.save()
            return True
        except BookModel.DoesNotExist:
            return False
    
    def _to_entity(self, model: BookModel) -> Book:
        return Book(
            id=model.id,
            title=model.title,
            author=model.author,
            price=model.price,
            stock=model.stock
        )


class DjangoCartRepository(CartRepositoryInterface):
    """Django ORM implementation of CartRepository"""
    
    def get_by_customer_id(self, customer_id: int) -> Optional[Cart]:
        try:
            model = CartModel.objects.get(customer_id=customer_id)
            return self._to_entity(model)
        except CartModel.DoesNotExist:
            return None
    
    def create(self, cart: Cart) -> Cart:
        model = CartModel.objects.create(customer_id=cart.customer_id)
        return self._to_entity(model)
    
    def get_or_create(self, customer_id: int) -> Cart:
        model, created = CartModel.objects.get_or_create(customer_id=customer_id)
        return self._to_entity(model)
    
    def _to_entity(self, model: CartModel) -> Cart:
        return Cart(
            id=model.id,
            customer_id=model.customer_id,
            created_at=model.created_at
        )


class DjangoCartItemRepository(CartItemRepositoryInterface):
    """Django ORM implementation of CartItemRepository"""
    
    def get_by_cart_id(self, cart_id: int) -> List[CartItem]:
        models = CartItemModel.objects.filter(cart_id=cart_id)
        return [self._to_entity(m) for m in models]
    
    def get_by_id(self, item_id: int) -> Optional[CartItem]:
        try:
            model = CartItemModel.objects.get(id=item_id)
            return self._to_entity(model)
        except CartItemModel.DoesNotExist:
            return None
    
    def get_by_cart_and_book(self, cart_id: int, book_id: int) -> Optional[CartItem]:
        try:
            model = CartItemModel.objects.get(cart_id=cart_id, book_id=book_id)
            return self._to_entity(model)
        except CartItemModel.DoesNotExist:
            return None
    
    def create(self, cart_item: CartItem) -> CartItem:
        model = CartItemModel.objects.create(
            cart_id=cart_item.cart_id,
            book_id=cart_item.book_id,
            quantity=cart_item.quantity
        )
        return self._to_entity(model)
    
    def update(self, cart_item: CartItem) -> CartItem:
        model = CartItemModel.objects.get(id=cart_item.id)
        model.quantity = cart_item.quantity
        model.save()
        return self._to_entity(model)
    
    def delete(self, item_id: int) -> bool:
        try:
            CartItemModel.objects.filter(id=item_id).delete()
            return True
        except:
            return False
    
    def delete_by_cart_id(self, cart_id: int) -> bool:
        CartItemModel.objects.filter(cart_id=cart_id).delete()
        return True
    
    def get_cart_total(self, cart_id: int) -> float:
        items = CartItemModel.objects.filter(cart_id=cart_id).select_related('book')
        total = sum(item.book.price * item.quantity for item in items)
        return total
    
    def get_cart_count(self, cart_id: int) -> int:
        result = CartItemModel.objects.filter(cart_id=cart_id).aggregate(
            total=Sum('quantity')
        )
        return result['total'] or 0
    
    def _to_entity(self, model: CartItemModel) -> CartItem:
        return CartItem(
            id=model.id,
            cart_id=model.cart_id,
            book_id=model.book_id,
            quantity=model.quantity
        )
