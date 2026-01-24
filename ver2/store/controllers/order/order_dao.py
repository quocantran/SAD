"""
OrderDAO - Data Access Object cho Order (Đơn hàng)
Xử lý các thao tác liên quan đến đơn hàng và thanh toán
"""
from typing import List, Optional
from store.models.order.order import Order
from store.models.order.order_item import OrderItem
from store.models.order.shipping import Shipping
from store.controllers.cart.cart_dao import CartDAO


class OrderDAO:
    """
    OrderDAO - Lớp truy cập dữ liệu cho Order
    Thực hiện các thao tác CRUD với đơn hàng
    """

    def __init__(self):
        self.cart_dao = CartDAO()

    # ============ Checkout ============

    def checkout(self, customer_id: int, shipping_id: int = None, 
                 shipping_address: str = '', payment_method: str = 'cod', 
                 note: str = '') -> dict:
        """
        Đặt hàng
        - Tạo Order với thông tin shipping, payment
        - Giảm stock của sách
        - Xóa giỏ hàng
        """
        cart = self.cart_dao.get_or_create_cart(customer_id)
        if not cart:
            return {'success': False, 'message': 'Không tìm thấy giỏ hàng'}
        
        cart_items = list(cart.items.select_related('book').all())
        if not cart_items:
            return {'success': False, 'message': 'Giỏ hàng trống'}
        
        # Kiểm tra stock
        for item in cart_items:
            if item.book.stock < item.quantity:
                return {
                    'success': False, 
                    'message': f'Sách "{item.book.title}" không đủ số lượng trong kho'
                }
        
        # Tính subtotal trước để kiểm tra điều kiện shipping
        subtotal = sum(item.get_subtotal() for item in cart_items)
        
        # Lấy thông tin shipping
        shipping = None
        shipping_fee = 0
        if shipping_id:
            try:
                shipping = Shipping.objects.get(id=shipping_id, is_active=True)
                # Kiểm tra đơn hàng có đủ điều kiện cho phương thức vận chuyển này không
                if not shipping.is_available_for_amount(subtotal):
                    return {
                        'success': False,
                        'message': f'Đơn hàng phải từ {shipping.min_order_amount:,.0f}đ để sử dụng "{shipping.method_name}"'
                    }
                shipping_fee = shipping.fee
            except Shipping.DoesNotExist:
                pass
        
        # Tính tổng tiền
        total_price = subtotal + shipping_fee
        
        # Tạo đơn hàng
        order = Order.objects.create(
            customer_id=customer_id,
            shipping=shipping,
            shipping_address=shipping_address,
            payment_method=payment_method,
            subtotal=subtotal,
            shipping_fee=shipping_fee,
            total_price=total_price,
            note=note,
            status='pending'
        )
        
        # Tạo order items và giảm stock
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                book=item.book,
                book_title=item.book.title,
                quantity=item.quantity,
                price=item.book.price
            )
            item.book.decrease_stock(item.quantity)
        
        # Xóa giỏ hàng
        cart.clear()
        
        return {
            'success': True, 
            'message': 'Đặt hàng thành công',
            'order': order
        }

    # ============ Shipping Methods ============

    def get_all_shipping_methods(self) -> List[Shipping]:
        """Lấy danh sách phương thức giao hàng"""
        return list(Shipping.objects.filter(is_active=True))

    def get_shipping_by_id(self, shipping_id: int) -> Optional[Shipping]:
        """Lấy phương thức giao hàng theo ID"""
        try:
            return Shipping.objects.get(id=shipping_id, is_active=True)
        except Shipping.DoesNotExist:
            return None

    # ============ Order Management ============

    def get_order_by_id(self, order_id: int) -> Optional[Order]:
        """Lấy đơn hàng theo ID"""
        try:
            return Order.objects.prefetch_related('items').get(id=order_id)
        except Order.DoesNotExist:
            return None

    def get_customer_orders(self, customer_id: int) -> List[Order]:
        """Lấy danh sách đơn hàng của khách"""
        return list(Order.objects.filter(customer_id=customer_id).prefetch_related('items'))

    def get_all_orders(self) -> List[Order]:
        """Lấy tất cả đơn hàng (cho nhân viên)"""
        return list(Order.objects.select_related('customer', 'shipping').prefetch_related('items').all())

    def get_orders_by_status(self, status: str) -> List[Order]:
        """Lấy đơn hàng theo trạng thái"""
        return list(Order.objects.filter(status=status).select_related('customer', 'shipping'))

    def update_order_status(self, order_id: int, status: str) -> dict:
        """Cập nhật trạng thái đơn hàng"""
        order = self.get_order_by_id(order_id)
        if not order:
            return {'success': False, 'message': 'Không tìm thấy đơn hàng'}
        
        # Không cho cập nhật đơn đã hủy
        if order.status == 'cancelled':
            return {'success': False, 'message': 'Không thể cập nhật đơn hàng đã hủy'}
        
        valid_statuses = [s[0] for s in Order.STATUS_CHOICES]
        if status not in valid_statuses:
            return {'success': False, 'message': 'Trạng thái không hợp lệ'}
        
        # Nếu hủy đơn hàng, hoàn lại stock
        if status == 'cancelled' and order.status != 'cancelled':
            for item in order.items.all():
                if item.book:
                    item.book.increase_stock(item.quantity)
        
        order.status = status
        order.save()
        return {'success': True, 'message': 'Cập nhật trạng thái thành công', 'order': order}

    def cancel_order(self, order_id: int, customer_id: int) -> dict:
        """Khách hàng hủy đơn hàng (chỉ khi đang pending hoặc confirmed)"""
        try:
            order = Order.objects.get(id=order_id, customer_id=customer_id)
        except Order.DoesNotExist:
            return {'success': False, 'message': 'Không tìm thấy đơn hàng'}
        
        # Cho phép hủy khi pending hoặc confirmed, không cho hủy khi đang shipping trở đi
        if order.status not in ['pending', 'confirmed']:
            return {'success': False, 'message': 'Không thể hủy đơn hàng đang giao hoặc đã giao'}
        
        # Hoàn lại stock
        for item in order.items.all():
            if item.book:
                item.book.increase_stock(item.quantity)
        
        order.status = 'cancelled'
        order.save()
        return {'success': True, 'message': 'Đã hủy đơn hàng'}
