"""
CustomerDAO - Data Access Object cho Customer
Theo thiết kế UML:
    + register()
    + viewCart()
"""
from typing import Optional
from store.models.customer.customer import Customer
from store.models.customer.address import Address
from store.models.order.cart import Cart


class CustomerDAO:
    """
    CustomerDAO - Lớp truy cập dữ liệu cho Customer
    Thực hiện các thao tác CRUD với bảng customers
    """

    def get_customer_by_id(self, customer_id: int) -> Optional[Customer]:
        """Lấy khách hàng theo ID"""
        try:
            return Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return None

    def get_customer_by_email(self, email: str) -> Optional[Customer]:
        """Lấy khách hàng theo email"""
        try:
            return Customer.objects.get(email=email)
        except Customer.DoesNotExist:
            return None

    def register(self, name: str, email: str, password: str, phone: str = None) -> Customer:
        """
        Đăng ký khách hàng mới - theo thiết kế UML
        """
        customer = Customer(name=name, email=email, phone=phone)
        customer.set_password(password)
        customer.save()
        # Tạo giỏ hàng cho khách hàng
        Cart.objects.create(customer=customer)
        return customer

    def authenticate(self, email: str, password: str) -> Optional[Customer]:
        """Xác thực đăng nhập"""
        customer = self.get_customer_by_email(email)
        if customer and customer.check_password(password):
            return customer
        return None

    def update_customer(self, customer_id: int, **kwargs) -> Optional[Customer]:
        """Cập nhật thông tin khách hàng"""
        customer = self.get_customer_by_id(customer_id)
        if customer:
            for key, value in kwargs.items():
                if hasattr(customer, key) and key != 'password':
                    setattr(customer, key, value)
            customer.save()
            return customer
        return None

    def view_cart(self, customer_id: int) -> Optional[Cart]:
        """
        Xem giỏ hàng của khách - theo thiết kế UML
        """
        try:
            return Cart.objects.prefetch_related('items__book').get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return None

    # ============ Address Management ============

    def add_address(self, customer_id: int, num: str, street: str, city: str, 
                    is_default: bool = False) -> Optional[Address]:
        """Thêm địa chỉ cho khách hàng"""
        customer = self.get_customer_by_id(customer_id)
        if not customer:
            return None
        
        if is_default:
            # Bỏ default cũ
            Address.objects.filter(customer=customer, is_default=True).update(is_default=False)
        
        address = Address(
            customer=customer,
            num=num,
            street=street,
            city=city,
            is_default=is_default
        )
        address.save()
        return address

    def get_addresses(self, customer_id: int):
        """Lấy danh sách địa chỉ của khách hàng"""
        return list(Address.objects.filter(customer_id=customer_id))

    def get_default_address(self, customer_id: int) -> Optional[Address]:
        """Lấy địa chỉ mặc định của khách hàng"""
        try:
            return Address.objects.get(customer_id=customer_id, is_default=True)
        except Address.DoesNotExist:
            # Trả về địa chỉ đầu tiên nếu không có default
            addresses = Address.objects.filter(customer_id=customer_id)
            return addresses.first() if addresses.exists() else None

    def get_address_by_id(self, address_id: int, customer_id: int) -> Optional[Address]:
        """Lấy địa chỉ theo ID (đảm bảo thuộc về customer)"""
        try:
            return Address.objects.get(id=address_id, customer_id=customer_id)
        except Address.DoesNotExist:
            return None

    def update_address(self, address_id: int, customer_id: int, num: str = None, 
                       street: str = None, city: str = None, is_default: bool = None) -> dict:
        """Cập nhật địa chỉ"""
        address = self.get_address_by_id(address_id, customer_id)
        if not address:
            return {'success': False, 'message': 'Không tìm thấy địa chỉ'}
        
        if num:
            address.num = num
        if street:
            address.street = street
        if city:
            address.city = city
        
        # Xử lý is_default (chỉ khi được truyền vào, không phải None)
        if is_default is not None:
            if is_default:
                # Bỏ default cũ của các địa chỉ khác
                Address.objects.filter(customer_id=customer_id, is_default=True).update(is_default=False)
                address.is_default = True
            else:
                # Bỏ default cho địa chỉ này
                address.is_default = False
        
        address.save()
        return {'success': True, 'message': 'Cập nhật địa chỉ thành công', 'address': address}

    def delete_address(self, address_id: int, customer_id: int) -> dict:
        """Xóa địa chỉ"""
        address = self.get_address_by_id(address_id, customer_id)
        if not address:
            return {'success': False, 'message': 'Không tìm thấy địa chỉ'}
        
        address.delete()
        return {'success': True, 'message': 'Đã xóa địa chỉ'}

    def set_default_address(self, address_id: int, customer_id: int) -> dict:
        """Đặt địa chỉ làm mặc định"""
        address = self.get_address_by_id(address_id, customer_id)
        if not address:
            return {'success': False, 'message': 'Không tìm thấy địa chỉ'}
        
        # Bỏ default cũ
        Address.objects.filter(customer_id=customer_id, is_default=True).update(is_default=False)
        address.is_default = True
        address.save()
        return {'success': True, 'message': 'Đã đặt làm địa chỉ mặc định'}
