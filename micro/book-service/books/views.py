from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .models import Book
from .serializers import BookSerializer


class BookListView(APIView):
    """GET /api/books/ - Danh sách sách"""
    
    def get(self, request):
        books = Book.objects.all()
        
        # Search
        search = request.query_params.get('search', '')
        if search:
            books = books.filter(Q(title__icontains=search) | Q(author__icontains=search))
        
        # Sort
        sort_by = request.query_params.get('sort', 'title')
        if sort_by == 'price_asc':
            books = books.order_by('price')
        elif sort_by == 'price_desc':
            books = books.order_by('-price')
        elif sort_by == 'author':
            books = books.order_by('author')
        else:
            books = books.order_by('title')
        
        return Response({
            'success': True,
            'books': BookSerializer(books, many=True).data
        })


class BookDetailView(APIView):
    """GET /api/books/<id>/ - Chi tiết sách"""
    
    def get(self, request, book_id):
        try:
            book = Book.objects.get(id=book_id)
            return Response({
                'success': True,
                'book': BookSerializer(book).data
            })
        except Book.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Sách không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)


class BookStockView(APIView):
    """
    GET /api/books/<id>/stock/ - Kiểm tra tồn kho
    PUT /api/books/<id>/stock/ - Cập nhật tồn kho (for cart service)
    """
    
    def get(self, request, book_id):
        try:
            book = Book.objects.get(id=book_id)
            return Response({
                'success': True,
                'book_id': book.id,
                'stock': book.stock
            })
        except Book.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Sách không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)
    
    def put(self, request, book_id):
        try:
            book = Book.objects.get(id=book_id)
            new_stock = request.data.get('stock')
            if new_stock is not None:
                book.stock = new_stock
                book.save()
            return Response({
                'success': True,
                'book_id': book.id,
                'stock': book.stock
            })
        except Book.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Sách không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)


class BookValidateView(APIView):
    """GET /api/books/<id>/validate/ - Xác thực sách tồn tại và có đủ stock"""
    
    def get(self, request, book_id):
        quantity = int(request.query_params.get('quantity', 1))
        try:
            book = Book.objects.get(id=book_id)
            if book.stock >= quantity:
                return Response({
                    'valid': True,
                    'book': BookSerializer(book).data
                })
            else:
                return Response({
                    'valid': False,
                    'message': f'Chỉ còn {book.stock} cuốn trong kho!'
                })
        except Book.DoesNotExist:
            return Response({
                'valid': False,
                'message': 'Sách không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)


class BookDecreaseStockView(APIView):
    """POST /api/books/<id>/decrease-stock/ - Giảm tồn kho (cart-service gọi khi checkout)"""
    
    def post(self, request, book_id):
        quantity = int(request.data.get('quantity', 0))
        try:
            book = Book.objects.get(id=book_id)
            
            if quantity <= 0:
                return Response({
                    'success': False,
                    'message': 'Số lượng phải lớn hơn 0!'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if book.stock < quantity:
                return Response({
                    'success': False,
                    'message': f'Không đủ tồn kho! Chỉ còn {book.stock} cuốn.',
                    'available_stock': book.stock
                }, status=status.HTTP_400_BAD_REQUEST)
            
            book.stock -= quantity
            book.save()
            
            return Response({
                'success': True,
                'message': f'Đã giảm {quantity} cuốn "{book.title}"',
                'book_id': book.id,
                'new_stock': book.stock
            })
        except Book.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Sách không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)
