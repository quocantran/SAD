"""
Customer Views - Xử lý các request liên quan đến khách hàng
Sử dụng CustomerDAO để truy cập dữ liệu
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from store.controllers.customer.customer_dao import CustomerDAO


from store.controllers.order.order_dao import OrderDAO as CustomerOrderDAO


def home(request):
    """Trang chủ"""
    return render(request, 'home.html')


def register(request):
    """Đăng ký khách hàng mới"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        phone = request.POST.get('phone', '')
        
        # Validate
        if not all([name, email, password]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
            return render(request, 'customers/register.html')
        
        if password != confirm_password:
            messages.error(request, 'Mật khẩu xác nhận không khớp')
            return render(request, 'customers/register.html')
        
        customer_dao = CustomerDAO()
        
        # Kiểm tra email đã tồn tại
        if customer_dao.get_customer_by_email(email):
            messages.error(request, 'Email đã được sử dụng')
            return render(request, 'customers/register.html')
        
        # Đăng ký
        customer = customer_dao.register(name, email, password, phone)
        messages.success(request, 'Đăng ký thành công! Vui lòng đăng nhập.')
        return redirect('customers:login')
    
    return render(request, 'customers/register.html')


def login(request):
    """Đăng nhập khách hàng"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        customer_dao = CustomerDAO()
        customer = customer_dao.authenticate(email, password)
        
        if customer:
            request.session['customer_id'] = customer.id
            request.session['customer_name'] = customer.name
            messages.success(request, f'Xin chào, {customer.name}!')
            return redirect('customers:home')
        else:
            messages.error(request, 'Email hoặc mật khẩu không đúng')
    
    return render(request, 'customers/login.html')


def logout(request):
    """Đăng xuất khách hàng"""
    if 'customer_id' in request.session:
        del request.session['customer_id']
    if 'customer_name' in request.session:
        del request.session['customer_name']
    
    messages.success(request, 'Đã đăng xuất')
    return redirect('customers:home')


def profile(request):
    """Xem và cập nhật profile"""
    if not request.session.get('customer_id'):
        return redirect('customers:login')
    
    customer_dao = CustomerDAO()
    customer = customer_dao.get_customer_by_id(request.session['customer_id'])
    
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        
        customer_dao.update_customer(customer.id, name=name, phone=phone)
        request.session['customer_name'] = name
        messages.success(request, 'Cập nhật thông tin thành công')
        return redirect('customers:profile')
    
    # Lấy địa chỉ
    addresses = customer_dao.get_addresses(customer.id)
    
    # Lấy đơn hàng gần đây (tối đa 5 đơn)
    order_dao = CustomerOrderDAO()
    orders = order_dao.get_customer_orders(customer.id)[:5]
    
    return render(request, 'customers/profile.html', {
        'customer': customer,
        'addresses': addresses,
        'orders': orders
    })


def login_required(view_func):
    """Decorator kiểm tra đăng nhập khách hàng"""
    def wrapper(request, *args, **kwargs):
        if not request.session.get('customer_id'):
            messages.warning(request, 'Vui lòng đăng nhập')
            return redirect('customers:login')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def add_address(request):
    """Thêm địa chỉ mới"""
    if request.method == 'POST':
        num = request.POST.get('num')
        street = request.POST.get('street')
        city = request.POST.get('city')
        is_default = request.POST.get('is_default') == 'on'
        
        if not all([num, street, city]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin')
        else:
            customer_dao = CustomerDAO()
            customer_id = request.session.get('customer_id')
            customer_dao.add_address(customer_id, num, street, city, is_default)
            messages.success(request, 'Đã thêm địa chỉ mới')
        
        return redirect('customers:profile')
    
    return render(request, 'customers/add_address.html')


@login_required
def edit_address(request, address_id):
    """Chỉnh sửa địa chỉ"""
    customer_dao = CustomerDAO()
    customer_id = request.session.get('customer_id')
    address = customer_dao.get_address_by_id(address_id, customer_id)
    
    if not address:
        messages.error(request, 'Không tìm thấy địa chỉ')
        return redirect('customers:profile')
    
    if request.method == 'POST':
        num = request.POST.get('num')
        street = request.POST.get('street')
        city = request.POST.get('city')
        is_default = request.POST.get('is_default') == 'on'
        
        result = customer_dao.update_address(
            address_id=address_id,
            customer_id=customer_id,
            num=num,
            street=street,
            city=city,
            is_default=is_default
        )
        
        if result['success']:
            messages.success(request, result['message'])
        else:
            messages.error(request, result['message'])
        
        return redirect('customers:profile')
    
    return render(request, 'customers/edit_address.html', {'address': address})


@login_required
def delete_address(request, address_id):
    """Xóa địa chỉ"""
    if request.method == 'POST':
        customer_dao = CustomerDAO()
        customer_id = request.session.get('customer_id')
        
        result = customer_dao.delete_address(address_id, customer_id)
        
        if result['success']:
            messages.success(request, result['message'])
        else:
            messages.error(request, result['message'])
    
    return redirect('customers:profile')


@login_required
def set_default_address(request, address_id):
    """Đặt địa chỉ làm mặc định"""
    if request.method == 'POST':
        customer_dao = CustomerDAO()
        customer_id = request.session.get('customer_id')
        
        result = customer_dao.set_default_address(address_id, customer_id)
        
        if result['success']:
            messages.success(request, result['message'])
        else:
            messages.error(request, result['message'])
    
    return redirect('customers:profile')
