"""
Staff Views - Xử lý các request liên quan đến nhân viên và quản lý kho
Sử dụng StaffDAO và BookDAO để truy cập dữ liệu
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from store.controllers.staff.staff_dao import StaffDAO
from store.controllers.book.book_dao import BookDAO


from store.controllers.order.order_dao import OrderDAO
from store.models.order.order import Order

ITEMS_PER_PAGE = 5


def staff_required(view_func):
    """Decorator kiểm tra đăng nhập nhân viên"""
    def wrapper(request, *args, **kwargs):
        if not request.session.get('staff_id'):
            messages.warning(request, 'Vui lòng đăng nhập với tài khoản nhân viên')
            return redirect('staff:login')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Decorator kiểm tra quyền Admin"""
    def wrapper(request, *args, **kwargs):
        if not request.session.get('staff_id'):
            messages.warning(request, 'Vui lòng đăng nhập với tài khoản nhân viên')
            return redirect('staff:login')
        if request.session.get('staff_role') != 'admin':
            messages.error(request, 'Bạn không có quyền truy cập chức năng này')
            return redirect('staff:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def sales_required(view_func):
    """Decorator kiểm tra quyền nhân viên bán hàng (sales hoặc admin)"""
    def wrapper(request, *args, **kwargs):
        if not request.session.get('staff_id'):
            messages.warning(request, 'Vui lòng đăng nhập với tài khoản nhân viên')
            return redirect('staff:login')
        staff_role = request.session.get('staff_role')
        if staff_role not in ['sales', 'admin']:
            messages.error(request, 'Chỉ nhân viên bán hàng mới có quyền truy cập chức năng này')
            return redirect('staff:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def staff_login(request):
    """Đăng nhập nhân viên"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        staff_dao = StaffDAO()
        staff = staff_dao.authenticate_staff(email, password)
        
        if staff:
            request.session['staff_id'] = staff.id
            request.session['staff_name'] = staff.name
            request.session['staff_role'] = staff.role
            messages.success(request, f'Xin chào, {staff.name}!')
            return redirect('staff:dashboard')
        else:
            messages.error(request, 'Email hoặc mật khẩu không đúng')
    
    return render(request, 'staff/login.html')


def staff_logout(request):
    """Đăng xuất nhân viên"""
    keys_to_remove = ['staff_id', 'staff_name', 'staff_role']
    for key in keys_to_remove:
        if key in request.session:
            del request.session[key]
    
    messages.success(request, 'Đã đăng xuất')
    return redirect('staff:login')


@staff_required
def dashboard(request):
    """Dashboard nhân viên"""
    staff_dao = StaffDAO()
    report = staff_dao.get_inventory_report()
    low_stock = staff_dao.get_low_stock_books(threshold=10)[:5]
    
    return render(request, 'staff/dashboard.html', {
        'report': report,
        'low_stock_books': low_stock
    })


@staff_required
def inventory_list(request):
    """Danh sách tồn kho"""
    book_dao = BookDAO()
    books = book_dao.get_all_books()
    categories = book_dao.get_all_categories()
    
    # Phân trang
    paginator = Paginator(books, ITEMS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'staff/inventory_list.html', {
        'books': page_obj,
        'page_obj': page_obj,
        'categories': categories
    })


@staff_required
def import_book(request, book_id):
    """Nhập sách vào kho"""
    book_dao = BookDAO()
    book = book_dao.get_book_by_id(book_id)
    
    if not book:
        messages.error(request, 'Không tìm thấy sách')
        return redirect('staff:inventory_list')
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 0))
        
        if quantity <= 0:
            messages.error(request, 'Số lượng phải lớn hơn 0')
        else:
            staff_dao = StaffDAO()
            staff_id = request.session.get('staff_id')
            result = staff_dao.import_book(book_id, quantity, staff_id)
            
            if result['success']:
                messages.success(request, result['message'])
                return redirect('staff:inventory_list')
            else:
                messages.error(request, result['message'])
    
    return render(request, 'staff/import_book.html', {'book': book})


@staff_required
def add_new_book(request):
    """Thêm sách mới vào kho"""
    book_dao = BookDAO()
    categories = book_dao.get_all_categories()
    
    if request.method == 'POST':
        title = request.POST.get('title')
        author = request.POST.get('author')
        price = float(request.POST.get('price', 0))
        quantity = int(request.POST.get('quantity', 0))
        description = request.POST.get('description', '')
        category_id = request.POST.get('category_id')
        
        if not all([title, author, price]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
        else:
            staff_dao = StaffDAO()
            staff_id = request.session.get('staff_id')
            
            result = staff_dao.add_new_book_to_warehouse(
                title=title,
                author=author,
                price=price,
                quantity=quantity,
                description=description,
                category_id=int(category_id) if category_id else None,
                staff_id=staff_id
            )
            
            if result['success']:
                messages.success(request, result['message'])
                return redirect('staff:inventory_list')
            else:
                messages.error(request, result['message'])
    
    return render(request, 'staff/add_book.html', {'categories': categories})


@staff_required
def edit_book(request, book_id):
    """Sửa thông tin sách"""
    book_dao = BookDAO()
    book = book_dao.get_book_by_id(book_id)
    
    if not book:
        messages.error(request, 'Không tìm thấy sách')
        return redirect('staff:inventory_list')
    
    categories = book_dao.get_all_categories()
    
    if request.method == 'POST':
        title = request.POST.get('title')
        author = request.POST.get('author')
        price = float(request.POST.get('price', 0))
        description = request.POST.get('description', '')
        category_id = request.POST.get('category_id')
        
        if not all([title, author, price]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
        else:
            updated_book = book_dao.update_book(
                book_id=book_id,
                title=title,
                author=author,
                price=price,
                description=description,
                category_id=int(category_id) if category_id else None
            )
            
            if updated_book:
                messages.success(request, f'Đã cập nhật sách "{updated_book.title}"')
                return redirect('staff:inventory_list')
            else:
                messages.error(request, 'Không thể cập nhật sách')
    
    return render(request, 'staff/edit_book.html', {
        'book': book,
        'categories': categories
    })


@staff_required
def delete_book(request, book_id):
    """Xóa sách"""
    if request.method == 'POST':
        book_dao = BookDAO()
        book = book_dao.get_book_by_id(book_id)
        
        if not book:
            messages.error(request, 'Không tìm thấy sách')
        else:
            book_title = book.title
            if book_dao.delete_book(book_id):
                messages.success(request, f'Đã xóa sách "{book_title}"')
            else:
                messages.error(request, 'Không thể xóa sách')
    
    return redirect('staff:inventory_list')


@staff_required
def low_stock_books(request):
    """Danh sách sách sắp hết"""
    threshold = int(request.GET.get('threshold', 10))
    staff_dao = StaffDAO()
    books = staff_dao.get_low_stock_books(threshold)
    
    return render(request, 'staff/low_stock.html', {
        'books': books,
        'threshold': threshold
    })


@staff_required
def inventory_report(request):
    """Báo cáo tồn kho"""
    staff_dao = StaffDAO()
    book_dao = BookDAO()
    
    report = staff_dao.get_inventory_report()
    categories = book_dao.get_all_categories()
    
    return render(request, 'staff/report.html', {
        'report': report,
        'categories': categories
    })


# ============ Quản lý nhân viên (chỉ Admin) ============

@admin_required
def staff_list(request):
    """Danh sách nhân viên"""
    staff_dao = StaffDAO()
    staff_members = staff_dao.get_all_staff()
    
    # Đếm số lượng theo role
    admin_count = sum(1 for s in staff_members if s.role == 'admin')
    warehouse_count = sum(1 for s in staff_members if s.role == 'warehouse')
    sales_count = sum(1 for s in staff_members if s.role == 'sales')
    
    return render(request, 'staff/staff_list.html', {
        'staff_members': staff_members,
        'admin_count': admin_count,
        'warehouse_count': warehouse_count,
        'sales_count': sales_count,
    })


@admin_required
def add_staff(request):
    """Thêm nhân viên mới"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role', 'warehouse')
        
        if not all([name, email, password]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
            return render(request, 'staff/add_staff.html')
        
        if password != confirm_password:
            messages.error(request, 'Mật khẩu xác nhận không khớp')
            return render(request, 'staff/add_staff.html')
        
        staff_dao = StaffDAO()
        result = staff_dao.create_staff(name, email, password, role)
        
        if result['success']:
            messages.success(request, result['message'])
            return redirect('staff:staff_list')
        else:
            messages.error(request, result['message'])
    
    return render(request, 'staff/add_staff.html')


@admin_required
def edit_staff(request, staff_id):
    """Chỉnh sửa thông tin nhân viên"""
    staff_dao = StaffDAO()
    staff = staff_dao.get_staff_by_id(staff_id)
    
    if not staff:
        messages.error(request, 'Không tìm thấy nhân viên')
        return redirect('staff:staff_list')
    
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')  # Có thể để trống nếu không đổi
        role = request.POST.get('role')
        
        result = staff_dao.update_staff(
            staff_id=staff_id,
            name=name,
            email=email,
            password=password if password else None,
            role=role
        )
        
        if result['success']:
            messages.success(request, result['message'])
            return redirect('staff:staff_list')
        else:
            messages.error(request, result['message'])
    
    return render(request, 'staff/edit_staff.html', {'staff': staff})


@admin_required
def delete_staff(request, staff_id):
    """Xóa nhân viên"""
    if request.method == 'POST':
        staff_dao = StaffDAO()
        current_staff_id = request.session.get('staff_id')
        
        result = staff_dao.delete_staff(staff_id, current_staff_id)
        
        if result['success']:
            messages.success(request, result['message'])
        else:
            messages.error(request, result['message'])
    
    return redirect('staff:staff_list')


# ============ Quản lý đơn hàng ============

@sales_required
def order_list(request):
    """Danh sách đơn hàng"""
    order_dao = OrderDAO()
    
    # Filter theo status nếu có
    status = request.GET.get('status')
    if status:
        orders = order_dao.get_orders_by_status(status)
    else:
        orders = order_dao.get_all_orders()
    
    # Thống kê số lượng đơn theo trạng thái
    order_stats = {
        'pending': Order.objects.filter(status='pending').count(),
        'confirmed': Order.objects.filter(status='confirmed').count(),
        'shipping': Order.objects.filter(status='shipping').count(),
        'delivered': Order.objects.filter(status='delivered').count(),
        'cancelled': Order.objects.filter(status='cancelled').count(),
    }
    
    # Phân trang
    paginator = Paginator(orders, ITEMS_PER_PAGE)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'staff/order_list.html', {
        'orders': page_obj,
        'page_obj': page_obj,
        'current_status': status,
        'status_choices': Order.STATUS_CHOICES,
        'order_stats': order_stats
    })


@sales_required
def order_detail(request, order_id):
    """Chi tiết đơn hàng"""
    order_dao = OrderDAO()
    order = order_dao.get_order_by_id(order_id)
    
    if not order:
        messages.error(request, 'Không tìm thấy đơn hàng')
        return redirect('staff:order_list')
    
    return render(request, 'staff/order_detail.html', {
        'order': order,
        'status_choices': Order.STATUS_CHOICES
    })


@sales_required
def update_order_status(request, order_id):
    """Cập nhật trạng thái đơn hàng"""
    if request.method == 'POST':
        status = request.POST.get('status')
        order_dao = OrderDAO()
        
        result = order_dao.update_order_status(order_id, status)
        
        if result['success']:
            messages.success(request, result['message'])
        else:
            messages.error(request, result['message'])
    
    return redirect('staff:order_detail', order_id=order_id)
