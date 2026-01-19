"""
Repository Interfaces - Abstract interfaces for data access
These define the contract that infrastructure layer must implement
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities import Customer, Book, Cart, CartItem


class CustomerRepositoryInterface(ABC):
    """Interface for Customer data access"""
    
    @abstractmethod
    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        pass
    
    @abstractmethod
    def get_by_email(self, email: str) -> Optional[Customer]:
        pass
    
    @abstractmethod
    def create(self, customer: Customer) -> Customer:
        pass
    
    @abstractmethod
    def exists_by_email(self, email: str) -> bool:
        pass


class BookRepositoryInterface(ABC):
    """Interface for Book data access"""
    
    @abstractmethod
    def get_all(self) -> List[Book]:
        pass
    
    @abstractmethod
    def get_by_id(self, book_id: int) -> Optional[Book]:
        pass
    
    @abstractmethod
    def search(self, query: str) -> List[Book]:
        pass
    
    @abstractmethod
    def update_stock(self, book_id: int, quantity: int) -> bool:
        pass


class CartRepositoryInterface(ABC):
    """Interface for Cart data access"""
    
    @abstractmethod
    def get_by_customer_id(self, customer_id: int) -> Optional[Cart]:
        pass
    
    @abstractmethod
    def create(self, cart: Cart) -> Cart:
        pass
    
    @abstractmethod
    def get_or_create(self, customer_id: int) -> Cart:
        pass


class CartItemRepositoryInterface(ABC):
    """Interface for CartItem data access"""
    
    @abstractmethod
    def get_by_cart_id(self, cart_id: int) -> List[CartItem]:
        pass
    
    @abstractmethod
    def get_by_id(self, item_id: int) -> Optional[CartItem]:
        pass
    
    @abstractmethod
    def get_by_cart_and_book(self, cart_id: int, book_id: int) -> Optional[CartItem]:
        pass
    
    @abstractmethod
    def create(self, cart_item: CartItem) -> CartItem:
        pass
    
    @abstractmethod
    def update(self, cart_item: CartItem) -> CartItem:
        pass
    
    @abstractmethod
    def delete(self, item_id: int) -> bool:
        pass
    
    @abstractmethod
    def delete_by_cart_id(self, cart_id: int) -> bool:
        pass
    
    @abstractmethod
    def get_cart_total(self, cart_id: int) -> float:
        pass
    
    @abstractmethod
    def get_cart_count(self, cart_id: int) -> int:
        pass
