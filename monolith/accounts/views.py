from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from .models import Customer


def register(request):
    """Xử lý đăng ký tài khoản"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        # Validate
        if not all([name, email, password, confirm_password]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin!')
            return render(request, 'accounts/register.html')
        
        if password != confirm_password:
            messages.error(request, 'Mật khẩu xác nhận không khớp!')
            return render(request, 'accounts/register.html')
        
        if len(password) < 6:
            messages.error(request, 'Mật khẩu phải có ít nhất 6 ký tự!')
            return render(request, 'accounts/register.html')
        
        # Check email exists
        if Customer.objects.filter(email=email).exists():
            messages.error(request, 'Email đã được sử dụng!')
            return render(request, 'accounts/register.html')
        
        # Create customer
        try:
            customer = Customer.objects.create(
                name=name,
                email=email,
                password=make_password(password)
            )
            messages.success(request, 'Đăng ký thành công! Vui lòng đăng nhập.')
            return redirect('login')
        except Exception as e:
            messages.error(request, f'Đã có lỗi xảy ra: {str(e)}')
            return render(request, 'accounts/register.html')
    
    return render(request, 'accounts/register.html')


def login(request):
    """Xử lý đăng nhập"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Validate
        if not all([email, password]):
            messages.error(request, 'Vui lòng điền đầy đủ thông tin!')
            return render(request, 'accounts/login.html')
        
        # Check customer
        try:
            customer = Customer.objects.get(email=email)
            if check_password(password, customer.password):
                # Lưu thông tin vào session
                request.session['customer_id'] = customer.id
                request.session['customer_name'] = customer.name
                request.session['customer_email'] = customer.email
                messages.success(request, f'Xin chào {customer.name}!')
                return redirect('home')
            else:
                messages.error(request, 'Mật khẩu không đúng!')
        except Customer.DoesNotExist:
            messages.error(request, 'Email không tồn tại!')
        
        return render(request, 'accounts/login.html')
    
    return render(request, 'accounts/login.html')


def logout(request):
    """Xử lý đăng xuất"""
    request.session.flush()
    messages.success(request, 'Đăng xuất thành công!')
    return redirect('login')


def home(request):
    """Trang chủ"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    context = {
        'customer_name': request.session.get('customer_name'),
    }
    return render(request, 'accounts/home.html', context)
