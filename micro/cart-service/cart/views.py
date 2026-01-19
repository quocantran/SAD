from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Sum
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer, AddToCartSerializer
from .services import CustomerServiceClient, BookServiceClient


class CartView(APIView):
    """GET /api/cart/<customer_id>/ - Xem giỏ hàng"""
    
    def get(self, request, customer_id):
        # Validate customer exists
        customer_result = CustomerServiceClient.validate_customer(customer_id)
        if not customer_result.get('valid'):
            return Response({
                'success': False,
                'message': 'Customer không hợp lệ!'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            cart_items = CartItem.objects.filter(cart=cart)
            
            # Get book details from book-service
            book_ids = [item.book_id for item in cart_items]
            books = BookServiceClient.get_books_by_ids(book_ids)
            
            items = []
            total = 0
            
            for item in cart_items:
                book = books.get(item.book_id, {})
                subtotal = book.get('price', 0) * item.quantity
                total += subtotal
                items.append({
                    'id': item.id,
                    'book_id': item.book_id,
                    'book': book,
                    'quantity': item.quantity,
                    'subtotal': subtotal
                })
            
            return Response({
                'success': True,
                'cart': {
                    'id': cart.id,
                    'customer_id': cart.customer_id,
                    'items': items,
                    'total': total,
                    'item_count': len(items)
                }
            })
        except Cart.DoesNotExist:
            return Response({
                'success': True,
                'cart': {
                    'customer_id': customer_id,
                    'items': [],
                    'total': 0,
                    'item_count': 0
                }
            })


class AddToCartView(APIView):
    """POST /api/cart/add/ - Thêm sách vào giỏ"""
    
    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        customer_id = serializer.validated_data['customer_id']
        book_id = serializer.validated_data['book_id']
        quantity = serializer.validated_data['quantity']
        
        # Validate customer
        customer_result = CustomerServiceClient.validate_customer(customer_id)
        if not customer_result.get('valid'):
            return Response({
                'success': False,
                'message': 'Customer không hợp lệ!'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate book and stock
        book_result = BookServiceClient.validate_book(book_id, quantity)
        if not book_result.get('valid'):
            return Response({
                'success': False,
                'message': book_result.get('message', 'Sách không hợp lệ!')
            }, status=status.HTTP_400_BAD_REQUEST)
        
        book = book_result.get('book', {})
        
        # Get or create cart
        cart, _ = Cart.objects.get_or_create(customer_id=customer_id)
        
        # Check if item exists
        try:
            cart_item = CartItem.objects.get(cart=cart, book_id=book_id)
            new_quantity = cart_item.quantity + quantity
            
            # Validate new total quantity
            if new_quantity > book.get('stock', 0):
                return Response({
                    'success': False,
                    'message': f"Tổng số lượng vượt quá tồn kho ({book.get('stock')} cuốn)!"
                }, status=status.HTTP_400_BAD_REQUEST)
            
            cart_item.quantity = new_quantity
            cart_item.save()
            
            return Response({
                'success': True,
                'message': f"Đã cập nhật \"{book.get('title')}\" trong giỏ hàng ({cart_item.quantity} cuốn)"
            })
        except CartItem.DoesNotExist:
            CartItem.objects.create(
                cart=cart,
                book_id=book_id,
                quantity=quantity
            )
            return Response({
                'success': True,
                'message': f"Đã thêm \"{book.get('title')}\" vào giỏ hàng!"
            }, status=status.HTTP_201_CREATED)


class UpdateCartItemView(APIView):
    """PUT /api/cart/items/<item_id>/ - Cập nhật số lượng"""
    
    def put(self, request, item_id):
        action = request.data.get('action')
        customer_id = request.data.get('customer_id')
        
        try:
            cart_item = CartItem.objects.get(id=item_id, cart__customer_id=customer_id)
        except CartItem.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Item không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get book info
        book_result = BookServiceClient.get_book(cart_item.book_id)
        book = book_result.get('book', {})
        book_title = book.get('title', 'Sản phẩm')
        book_stock = book.get('stock', 0)
        
        if action == 'increase':
            if cart_item.quantity < book_stock:
                cart_item.quantity += 1
                cart_item.save()
                return Response({
                    'success': True,
                    'message': f'Đã tăng số lượng "{book_title}"'
                })
            else:
                return Response({
                    'success': False,
                    'message': f'Đã đạt số lượng tối đa ({book_stock} cuốn)'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                return Response({
                    'success': True,
                    'message': f'Đã giảm số lượng "{book_title}"'
                })
            else:
                cart_item.delete()
                return Response({
                    'success': True,
                    'message': f'Đã xóa "{book_title}" khỏi giỏ hàng'
                })
        
        return Response({
            'success': False,
            'message': 'Action không hợp lệ!'
        }, status=status.HTTP_400_BAD_REQUEST)


class RemoveFromCartView(APIView):
    """DELETE /api/cart/items/<item_id>/ - Xóa khỏi giỏ"""
    
    def delete(self, request, item_id):
        customer_id = request.query_params.get('customer_id')
        
        try:
            cart_item = CartItem.objects.get(id=item_id, cart__customer_id=customer_id)
            book_result = BookServiceClient.get_book(cart_item.book_id)
            book_title = book_result.get('book', {}).get('title', 'Sản phẩm')
            cart_item.delete()
            
            return Response({
                'success': True,
                'message': f'Đã xóa "{book_title}" khỏi giỏ hàng!'
            })
        except CartItem.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Item không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)


class ClearCartView(APIView):
    """DELETE /api/cart/<customer_id>/clear/ - Xóa toàn bộ giỏ"""
    
    def delete(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            CartItem.objects.filter(cart=cart).delete()
            return Response({
                'success': True,
                'message': 'Đã xóa toàn bộ giỏ hàng!'
            })
        except Cart.DoesNotExist:
            return Response({
                'success': True,
                'message': 'Giỏ hàng trống!'
            })


class CartCountView(APIView):
    """GET /api/cart/<customer_id>/count/ - Đếm số lượng trong giỏ"""
    
    def get(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            count = CartItem.objects.filter(cart=cart).aggregate(
                total=Sum('quantity')
            )['total'] or 0
            return Response({
                'success': True,
                'count': count
            })
        except Cart.DoesNotExist:
            return Response({
                'success': True,
                'count': 0
            })


class CheckoutView(APIView):
    """POST /api/cart/<customer_id>/checkout/ - Thanh toán, gọi book-service giảm tồn kho"""
    
    def post(self, request, customer_id):
        # Validate customer
        customer_result = CustomerServiceClient.validate_customer(customer_id)
        if not customer_result.get('valid'):
            return Response({
                'success': False,
                'message': 'Customer không hợp lệ!'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            cart_items = CartItem.objects.filter(cart=cart)
            
            if not cart_items.exists():
                return Response({
                    'success': False,
                    'message': 'Giỏ hàng trống!'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get book info and validate stock for all items
            book_ids = [item.book_id for item in cart_items]
            books = BookServiceClient.get_books_by_ids(book_ids)
            
            for item in cart_items:
                book = books.get(item.book_id, {})
                if not book:
                    return Response({
                        'success': False,
                        'message': f'Sách ID {item.book_id} không tồn tại!'
                    }, status=status.HTTP_400_BAD_REQUEST)
                if item.quantity > book.get('stock', 0):
                    return Response({
                        'success': False,
                        'message': f'Sách "{book.get("title")}" chỉ còn {book.get("stock")} cuốn!'
                    }, status=status.HTTP_400_BAD_REQUEST)
            
            # Call book-service to decrease stock for each item
            total = 0
            for item in cart_items:
                book = books.get(item.book_id, {})
                # Call book-service API to decrease stock
                decrease_result = BookServiceClient.decrease_stock(item.book_id, item.quantity)
                
                if not decrease_result.get('success'):
                    # Rollback: in production, should implement proper saga pattern
                    return Response({
                        'success': False,
                        'message': f'Lỗi khi cập nhật tồn kho: {decrease_result.get("message")}'
                    }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                
                total += book.get('price', 0) * item.quantity
            
            # Clear cart after successful checkout
            cart_items.delete()
            
            return Response({
                'success': True,
                'message': f'🎉 Thanh toán thành công! Tổng tiền: {total:,.0f}đ. Cảm ơn bạn đã mua hàng!',
                'total': total
            })
            
        except Cart.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Giỏ hàng không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)
