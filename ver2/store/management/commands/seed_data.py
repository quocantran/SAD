"""
Command để tạo dữ liệu mẫu cho Bookstore Ver2
"""
from django.core.management.base import BaseCommand
from store.models import Book, Category, Staff, Shipping


class Command(BaseCommand):
    help = 'Tạo dữ liệu mẫu cho bookstore (categories, books, staff, shipping)'

    def handle(self, *args, **options):
        self.stdout.write('Đang tạo dữ liệu mẫu...')
        
        # Tạo Shipping Methods
        shipping_data = [
            {'method_name': 'Giao hàng tiêu chuẩn', 'fee': 30000, 'description': 'Giao trong 3-5 ngày làm việc', 'min_order_amount': 0},
            {'method_name': 'Giao hàng nhanh', 'fee': 50000, 'description': 'Giao trong 1-2 ngày làm việc', 'min_order_amount': 0},
            {'method_name': 'Giao hàng hỏa tốc', 'fee': 80000, 'description': 'Giao trong ngày (nội thành)', 'min_order_amount': 0},
            {'method_name': 'Miễn phí vận chuyển', 'fee': 0, 'description': 'Áp dụng cho đơn hàng trên 500.000đ', 'min_order_amount': 500000},
        ]
        
        for s_data in shipping_data:
            shipping, created = Shipping.objects.get_or_create(
                method_name=s_data['method_name'],
                defaults={
                    'fee': s_data['fee'], 
                    'description': s_data['description'],
                    'min_order_amount': s_data['min_order_amount']
                }
            )
            # Cập nhật min_order_amount nếu shipping đã tồn tại
            if not created:
                shipping.min_order_amount = s_data['min_order_amount']
                shipping.save()
            status = 'tạo mới' if created else 'đã cập nhật'
            self.stdout.write(f"  Vận chuyển: {shipping.method_name} - {status}")
        
        # Tạo Categories
        categories_data = [
            {'type': 'Văn học', 'description': 'Sách văn học trong và ngoài nước'},
            {'type': 'Khoa học', 'description': 'Sách khoa học tự nhiên và xã hội'},
            {'type': 'Kinh tế', 'description': 'Sách kinh doanh, tài chính, quản lý'},
            {'type': 'Kỹ năng', 'description': 'Sách kỹ năng sống, phát triển bản thân'},
            {'type': 'Công nghệ', 'description': 'Sách về công nghệ, lập trình'},
        ]
        
        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                type=cat_data['type'],
                defaults={'description': cat_data['description']}
            )
            categories[cat_data['type']] = category
            status = 'tạo mới' if created else 'đã tồn tại'
            self.stdout.write(f"  Danh mục: {category.type} - {status}")
        
        # Tạo Books
        books_data = [
            {'title': 'Đắc Nhân Tâm', 'author': 'Dale Carnegie', 'price': 85000, 'stock': 50, 'category': 'Kỹ năng'},
            {'title': 'Nhà Giả Kim', 'author': 'Paulo Coelho', 'price': 79000, 'stock': 40, 'category': 'Văn học'},
            {'title': 'Tư Duy Nhanh và Chậm', 'author': 'Daniel Kahneman', 'price': 150000, 'stock': 30, 'category': 'Khoa học'},
            {'title': 'Sapiens: Lược sử loài người', 'author': 'Yuval Noah Harari', 'price': 180000, 'stock': 25, 'category': 'Khoa học'},
            {'title': 'Cha Giàu Cha Nghèo', 'author': 'Robert Kiyosaki', 'price': 110000, 'stock': 35, 'category': 'Kinh tế'},
            {'title': 'Bí Mật Tư Duy Triệu Phú', 'author': 'T. Harv Eker', 'price': 95000, 'stock': 28, 'category': 'Kinh tế'},
            {'title': 'Clean Code', 'author': 'Robert C. Martin', 'price': 350000, 'stock': 20, 'category': 'Công nghệ'},
            {'title': 'Design Patterns', 'author': 'Gang of Four', 'price': 420000, 'stock': 15, 'category': 'Công nghệ'},
            {'title': 'Tuổi Trẻ Đáng Giá Bao Nhiêu', 'author': 'Rosie Nguyễn', 'price': 75000, 'stock': 45, 'category': 'Kỹ năng'},
            {'title': 'Truyện Kiều', 'author': 'Nguyễn Du', 'price': 65000, 'stock': 60, 'category': 'Văn học'},
        ]
        
        for book_data in books_data:
            category = categories.get(book_data['category'])
            book, created = Book.objects.get_or_create(
                title=book_data['title'],
                defaults={
                    'author': book_data['author'],
                    'price': book_data['price'],
                    'stock': book_data['stock'],
                    'category': category
                }
            )
            status = 'tạo mới' if created else 'đã tồn tại'
            self.stdout.write(f"  Sách: {book.title} - {status}")
        
        # Tạo tài khoản Admin mặc định (duy nhất)
        admin_email = 'admin@bookstore.com'
        admin = Staff.objects.filter(email=admin_email).first()
        if not admin:
            admin = Staff(
                name='Administrator',
                email=admin_email,
                role='admin'
            )
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(f"  Admin: {admin.name} ({admin.email}) - tạo mới")
        else:
            self.stdout.write(f"  Admin: {admin.name} ({admin.email}) - đã tồn tại")
        
        self.stdout.write(self.style.SUCCESS('Hoàn thành tạo dữ liệu mẫu!'))
        self.stdout.write('')
        self.stdout.write('Tài khoản Admin:')
        self.stdout.write('  Email: admin@bookstore.com')
        self.stdout.write('  Password: admin123')
        self.stdout.write('')
        self.stdout.write('Đăng nhập tại: http://localhost:8004/staff/login/')
        self.stdout.write('Admin có thể thêm nhân viên mới tại: Quản lý nhân viên')
