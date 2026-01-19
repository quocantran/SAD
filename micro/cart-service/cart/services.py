"""
Service clients for communicating with other microservices
"""
import requests
from django.conf import settings


class CustomerServiceClient:
    """Client for Customer Service"""
    
    @staticmethod
    def validate_customer(customer_id: int) -> dict:
        try:
            response = requests.get(
                f"{settings.CUSTOMER_SERVICE_URL}/customers/{customer_id}/validate/",
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'valid': False, 'error': str(e)}


class BookServiceClient:
    """Client for Book Service"""
    
    @staticmethod
    def get_book(book_id: int) -> dict:
        try:
            response = requests.get(
                f"{settings.BOOK_SERVICE_URL}/books/{book_id}/",
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def validate_book(book_id: int, quantity: int) -> dict:
        try:
            response = requests.get(
                f"{settings.BOOK_SERVICE_URL}/books/{book_id}/validate/",
                params={'quantity': quantity},
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'valid': False, 'error': str(e)}
    
    @staticmethod
    def get_books_by_ids(book_ids: list) -> dict:
        """Get multiple books by their IDs"""
        books = {}
        for book_id in book_ids:
            result = BookServiceClient.get_book(book_id)
            if result.get('success'):
                books[book_id] = result['book']
        return books
    
    @staticmethod
    def decrease_stock(book_id: int, quantity: int) -> dict:
        """Call book-service to decrease stock after checkout"""
        try:
            response = requests.post(
                f"{settings.BOOK_SERVICE_URL}/books/{book_id}/decrease-stock/",
                json={'quantity': quantity},
                timeout=5
            )
            return response.json()
        except Exception as e:
            return {'success': False, 'message': str(e)}
