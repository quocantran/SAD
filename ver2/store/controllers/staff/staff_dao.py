"""
StaffDAO - Data Access Object cho Staff
Chức năng: Quản lý nhân viên và nhập sách vào kho
"""
from typing import List, Optional
from store.models.staff.staff import Staff
from store.models.book.book import Book
from store.models.book.category import Category


class StaffDAO:
    """
    StaffDAO - Lớp truy cập dữ liệu cho Staff
    Thực hiện các thao tác liên quan đến nhân viên và quản lý kho
    """

    # ============ Staff Management ============
    
    def get_staff_by_id(self, staff_id: int) -> Optional[Staff]:
        """Lấy nhân viên theo ID"""
        try:
            return Staff.objects.get(id=staff_id)
        except Staff.DoesNotExist:
            return None

    def get_staff_by_email(self, email: str) -> Optional[Staff]:
        """Lấy nhân viên theo email"""
        try:
            return Staff.objects.get(email=email)
        except Staff.DoesNotExist:
            return None

    def register_staff(self, name: str, email: str, password: str, role: str = 'warehouse') -> Staff:
        """Đăng ký nhân viên mới"""
        staff = Staff(name=name, email=email, role=role)
        staff.set_password(password)
        staff.save()
        return staff

    def authenticate_staff(self, email: str, password: str) -> Optional[Staff]:
        """Xác thực đăng nhập nhân viên"""
        staff = self.get_staff_by_email(email)
        if staff and staff.check_password(password):
            return staff
        return None

    def get_all_staff(self) -> List[Staff]:
        """Lấy danh sách tất cả nhân viên"""
        return list(Staff.objects.all())

    def create_staff(self, name: str, email: str, password: str, role: str = 'warehouse') -> dict:
        """Tạo nhân viên mới (chỉ Admin có quyền)"""
        # Kiểm tra email đã tồn tại
        if self.get_staff_by_email(email):
            return {'success': False, 'message': 'Email đã được sử dụng'}
        
        staff = Staff(name=name, email=email, role=role)
        staff.set_password(password)
        staff.save()
        return {'success': True, 'message': f'Đã tạo nhân viên {name}', 'staff': staff}

    def update_staff(self, staff_id: int, name: str = None, email: str = None, 
                     password: str = None, role: str = None) -> dict:
        """Cập nhật thông tin nhân viên"""
        staff = self.get_staff_by_id(staff_id)
        if not staff:
            return {'success': False, 'message': 'Không tìm thấy nhân viên'}
        
        if email and email != staff.email:
            existing = self.get_staff_by_email(email)
            if existing:
                return {'success': False, 'message': 'Email đã được sử dụng'}
            staff.email = email
        
        if name:
            staff.name = name
        if role:
            staff.role = role
        if password:
            staff.set_password(password)
        
        staff.save()
        return {'success': True, 'message': f'Đã cập nhật nhân viên {staff.name}', 'staff': staff}

    def delete_staff(self, staff_id: int, current_staff_id: int) -> dict:
        """Xóa nhân viên (không thể xóa chính mình)"""
        if staff_id == current_staff_id:
            return {'success': False, 'message': 'Không thể xóa tài khoản của chính mình'}
        
        staff = self.get_staff_by_id(staff_id)
        if not staff:
            return {'success': False, 'message': 'Không tìm thấy nhân viên'}
        
        name = staff.name
        staff.delete()
        return {'success': True, 'message': f'Đã xóa nhân viên {name}'}

    # ============ Warehouse Management - Nhập sách vào kho ============

    def import_book(self, book_id: int, quantity: int, staff_id: int) -> dict:
        """
        Nhập sách vào kho - Chức năng chính của nhân viên
        """
        staff = self.get_staff_by_id(staff_id)
        if not staff:
            return {'success': False, 'message': 'Không tìm thấy nhân viên'}
        
        try:
            book = Book.objects.get(id=book_id)
            old_stock = book.stock
            book.increase_stock(quantity)
            return {
                'success': True,
                'message': f'Đã nhập {quantity} cuốn "{book.title}" vào kho',
                'book': book,
                'old_stock': old_stock,
                'new_stock': book.stock,
                'staff': staff
            }
        except Book.DoesNotExist:
            return {'success': False, 'message': 'Không tìm thấy sách'}

    def add_new_book_to_warehouse(self, title: str, author: str, price: float, 
                                   quantity: int, description: str = '', 
                                   category_id: int = None, staff_id: int = None) -> dict:
        """
        Thêm sách mới và nhập vào kho
        """
        if staff_id:
            staff = self.get_staff_by_id(staff_id)
            if not staff:
                return {'success': False, 'message': 'Không tìm thấy nhân viên'}
        
        book = Book(
            title=title,
            author=author,
            price=price,
            stock=quantity,
            description=description,
            category_id=category_id
        )
        book.save()
        
        return {
            'success': True,
            'message': f'Đã thêm sách mới "{title}" với số lượng {quantity}',
            'book': book
        }

    def get_low_stock_books(self, threshold: int = 10) -> List[Book]:
        """Lấy danh sách sách sắp hết (stock < threshold)"""
        return list(Book.objects.filter(stock__lt=threshold).order_by('stock'))

    def get_inventory_report(self) -> dict:
        """Báo cáo tồn kho"""
        from django.db.models import Sum, Count
        
        books = Book.objects.all()
        total_books = books.count()
        total_stock = books.aggregate(total=Sum('stock'))['total'] or 0
        low_stock = books.filter(stock__lt=10).count()
        out_of_stock = books.filter(stock=0).count()
        
        return {
            'total_books': total_books,
            'total_stock': total_stock,
            'low_stock_count': low_stock,
            'out_of_stock_count': out_of_stock
        }
