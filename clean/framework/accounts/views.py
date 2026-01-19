"""
Account Views - Controllers that use Use Cases
"""
from django.shortcuts import render, redirect
from django.contrib import messages

from usecases.customer_usecases import (
    RegisterCustomerUseCase,
    RegisterCustomerInput,
    LoginCustomerUseCase,
    LoginCustomerInput
)
from infrastructure.repositories import DjangoCustomerRepository
from infrastructure.password_hasher import DjangoPasswordHasher


def get_customer_repo():
    return DjangoCustomerRepository()


def get_password_hasher():
    return DjangoPasswordHasher()


def register(request):
    """Handle customer registration"""
    if request.method == 'POST':
        use_case = RegisterCustomerUseCase(
            customer_repo=get_customer_repo(),
            password_hasher=get_password_hasher()
        )
        
        input_data = RegisterCustomerInput(
            name=request.POST.get('name', ''),
            email=request.POST.get('email', ''),
            password=request.POST.get('password', ''),
            confirm_password=request.POST.get('confirm_password', '')
        )
        
        result = use_case.execute(input_data)
        
        if result.success:
            messages.success(request, result.message)
            return redirect('login')
        else:
            messages.error(request, result.message)
    
    return render(request, 'accounts/register.html')


def login(request):
    """Handle customer login"""
    if request.method == 'POST':
        use_case = LoginCustomerUseCase(
            customer_repo=get_customer_repo(),
            password_hasher=get_password_hasher()
        )
        
        input_data = LoginCustomerInput(
            email=request.POST.get('email', ''),
            password=request.POST.get('password', '')
        )
        
        result = use_case.execute(input_data)
        
        if result.success:
            # Store in session
            request.session['customer_id'] = result.customer.id
            request.session['customer_name'] = result.customer.name
            request.session['customer_email'] = result.customer.email
            messages.success(request, result.message)
            return redirect('home')
        else:
            messages.error(request, result.message)
    
    return render(request, 'accounts/login.html')


def logout(request):
    """Handle customer logout"""
    request.session.flush()
    messages.success(request, 'Đăng xuất thành công!')
    return redirect('login')


def home(request):
    """Home page"""
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('login')
    
    context = {
        'customer_name': request.session.get('customer_name'),
    }
    return render(request, 'accounts/home.html', context)
