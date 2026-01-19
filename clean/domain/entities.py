"""
Domain Entities - Core business objects
These are pure Python classes with no framework dependencies
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Customer:
    """Customer entity"""
    id: Optional[int] = None
    name: str = ""
    email: str = ""
    password: str = ""
    
    def __post_init__(self):
        if not self.email:
            raise ValueError("Email is required")
        if not self.name:
            raise ValueError("Name is required")


@dataclass
class Book:
    """Book entity"""
    id: Optional[int] = None
    title: str = ""
    author: str = ""
    price: float = 0.0
    stock: int = 0
    
    def __post_init__(self):
        if self.price < 0:
            raise ValueError("Price cannot be negative")
        if self.stock < 0:
            raise ValueError("Stock cannot be negative")
    
    def is_available(self) -> bool:
        return self.stock > 0
    
    def has_sufficient_stock(self, quantity: int) -> bool:
        return self.stock >= quantity


@dataclass
class Cart:
    """Cart entity"""
    id: Optional[int] = None
    customer_id: int = 0
    created_at: Optional[datetime] = None


@dataclass
class CartItem:
    """CartItem entity"""
    id: Optional[int] = None
    cart_id: int = 0
    book_id: int = 0
    quantity: int = 0
    book: Optional[Book] = None  # For displaying book info
    
    def __post_init__(self):
        if self.quantity < 1:
            raise ValueError("Quantity must be at least 1")
    
    @property
    def subtotal(self) -> float:
        if self.book:
            return self.book.price * self.quantity
        return 0.0
