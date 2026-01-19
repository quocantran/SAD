"""
Customer Use Cases - Application business logic for customer operations
"""

from typing import Optional
from dataclasses import dataclass
from domain.entities import Customer
from domain.exceptions import (
    CustomerAlreadyExistsException,
    CustomerNotFoundException,
    InvalidCredentialsException
)
from interfaces.repositories import CustomerRepositoryInterface


@dataclass
class RegisterCustomerInput:
    name: str
    email: str
    password: str
    confirm_password: str


@dataclass
class RegisterCustomerOutput:
    success: bool
    message: str
    customer: Optional[Customer] = None


@dataclass
class LoginCustomerInput:
    email: str
    password: str


@dataclass
class LoginCustomerOutput:
    success: bool
    message: str
    customer: Optional[Customer] = None


class RegisterCustomerUseCase:
    """Use case for customer registration"""
    
    def __init__(self, customer_repo: CustomerRepositoryInterface, password_hasher):
        self.customer_repo = customer_repo
        self.password_hasher = password_hasher
    
    def execute(self, input_data: RegisterCustomerInput) -> RegisterCustomerOutput:
        # Validate input
        if not all([input_data.name, input_data.email, input_data.password]):
            return RegisterCustomerOutput(
                success=False,
                message="Vui lòng điền đầy đủ thông tin!"
            )
        
        if input_data.password != input_data.confirm_password:
            return RegisterCustomerOutput(
                success=False,
                message="Mật khẩu xác nhận không khớp!"
            )
        
        if len(input_data.password) < 6:
            return RegisterCustomerOutput(
                success=False,
                message="Mật khẩu phải có ít nhất 6 ký tự!"
            )
        
        # Check if email exists
        if self.customer_repo.exists_by_email(input_data.email):
            return RegisterCustomerOutput(
                success=False,
                message="Email đã được sử dụng!"
            )
        
        # Create customer
        try:
            hashed_password = self.password_hasher.make_password(input_data.password)
            customer = Customer(
                name=input_data.name,
                email=input_data.email,
                password=hashed_password
            )
            created_customer = self.customer_repo.create(customer)
            return RegisterCustomerOutput(
                success=True,
                message="Đăng ký thành công! Vui lòng đăng nhập.",
                customer=created_customer
            )
        except Exception as e:
            return RegisterCustomerOutput(
                success=False,
                message=f"Đã có lỗi xảy ra: {str(e)}"
            )


class LoginCustomerUseCase:
    """Use case for customer login"""
    
    def __init__(self, customer_repo: CustomerRepositoryInterface, password_hasher):
        self.customer_repo = customer_repo
        self.password_hasher = password_hasher
    
    def execute(self, input_data: LoginCustomerInput) -> LoginCustomerOutput:
        # Validate input
        if not all([input_data.email, input_data.password]):
            return LoginCustomerOutput(
                success=False,
                message="Vui lòng điền đầy đủ thông tin!"
            )
        
        # Find customer
        customer = self.customer_repo.get_by_email(input_data.email)
        if not customer:
            return LoginCustomerOutput(
                success=False,
                message="Email không tồn tại!"
            )
        
        # Check password
        if not self.password_hasher.check_password(input_data.password, customer.password):
            return LoginCustomerOutput(
                success=False,
                message="Mật khẩu không đúng!"
            )
        
        return LoginCustomerOutput(
            success=True,
            message=f"Xin chào {customer.name}!",
            customer=customer
        )


class GetCustomerUseCase:
    """Use case for getting customer by ID"""
    
    def __init__(self, customer_repo: CustomerRepositoryInterface):
        self.customer_repo = customer_repo
    
    def execute(self, customer_id: int) -> Optional[Customer]:
        return self.customer_repo.get_by_id(customer_id)
