"""
Domain Exceptions - Custom business exceptions
"""


class DomainException(Exception):
    """Base domain exception"""
    pass


class CustomerAlreadyExistsException(DomainException):
    """Raised when customer email already exists"""
    pass


class CustomerNotFoundException(DomainException):
    """Raised when customer not found"""
    pass


class InvalidCredentialsException(DomainException):
    """Raised when login credentials are invalid"""
    pass


class BookNotFoundException(DomainException):
    """Raised when book not found"""
    pass


class InsufficientStockException(DomainException):
    """Raised when book stock is insufficient"""
    pass


class CartNotFoundException(DomainException):
    """Raised when cart not found"""
    pass


class CartItemNotFoundException(DomainException):
    """Raised when cart item not found"""
    pass
