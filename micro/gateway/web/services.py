"""
Service clients for communicating with microservices
"""
import requests
from django.conf import settings


class CustomerServiceClient:
    """Client for Customer Service"""
    
    @staticmethod
    def register(name: str, email: str, password: str, confirm_password: str) -> dict:
        try:
            response = requests.post(
                f"{settings.CUSTOMER_SERVICE_URL}/register/",
                json={
                    'name': name,
                    'email': email,
                    'password': password,
                    'confirm_password': confirm_password
                },
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    @staticmethod
    def login(email: str, password: str) -> dict:
        try:
            response = requests.post(
                f"{settings.CUSTOMER_SERVICE_URL}/login/",
                json={'email': email, 'password': password},
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    @staticmethod
    def get_customer(customer_id: int) -> dict:
        try:
            response = requests.get(
                f"{settings.CUSTOMER_SERVICE_URL}/customers/{customer_id}/",
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}


class BookServiceClient:
    """Client for Book Service"""
    
    @staticmethod
    def get_books(search: str = '', sort: str = 'title') -> dict:
        try:
            response = requests.get(
                f"{settings.BOOK_SERVICE_URL}/books/",
                params={'search': search, 'sort': sort},
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'books': [], 'message': str(e)}
    
    @staticmethod
    def get_book(book_id: int) -> dict:
        try:
            response = requests.get(
                f"{settings.BOOK_SERVICE_URL}/books/{book_id}/",
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}


class CartServiceClient:
    """Client for Cart Service"""
    
    @staticmethod
    def get_cart(customer_id: int) -> dict:
        try:
            response = requests.get(
                f"{settings.CART_SERVICE_URL}/cart/{customer_id}/",
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'cart': {'items': [], 'total': 0, 'item_count': 0}}
    
    @staticmethod
    def add_to_cart(customer_id: int, book_id: int, quantity: int) -> dict:
        try:
            response = requests.post(
                f"{settings.CART_SERVICE_URL}/cart/add/",
                json={
                    'customer_id': customer_id,
                    'book_id': book_id,
                    'quantity': quantity
                },
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    @staticmethod
    def update_cart_item(item_id: int, customer_id: int, action: str) -> dict:
        try:
            response = requests.put(
                f"{settings.CART_SERVICE_URL}/cart/items/{item_id}/",
                json={'customer_id': customer_id, 'action': action},
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    @staticmethod
    def remove_from_cart(item_id: int, customer_id: int) -> dict:
        try:
            response = requests.delete(
                f"{settings.CART_SERVICE_URL}/cart/items/{item_id}/remove/",
                params={'customer_id': customer_id},
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    @staticmethod
    def clear_cart(customer_id: int) -> dict:
        try:
            response = requests.delete(
                f"{settings.CART_SERVICE_URL}/cart/{customer_id}/clear/",
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}
    
    @staticmethod
    def get_cart_count(customer_id: int) -> int:
        try:
            response = requests.get(
                f"{settings.CART_SERVICE_URL}/cart/{customer_id}/count/",
                timeout=5
            )
            data = response.json()
            return data.get('count', 0)
        except:
            return 0
    
    @staticmethod
    def checkout(customer_id: int) -> dict:
        """Gọi cart-service checkout, cart-service sẽ gọi book-service giảm tồn kho"""
        try:
            response = requests.post(
                f"{settings.CART_SERVICE_URL}/cart/{customer_id}/checkout/",
                timeout=10  # Longer timeout for checkout
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}
