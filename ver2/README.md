# Bookstore Ver2 - DAO Pattern

## Mô tả

Version 2 của Bookstore sử dụng **DAO (Data Access Object) Pattern** theo thiết kế UML.

## Cấu trúc thư mục

```
ver2/
├── manage.py
├── bookstore/
│   ├── __init__.py
│   ├── settings.py
│   └── urls.py
└── store/
    ├── models/
    │   ├── book/
    │   │   ├── book.py          # Book model
    │   │   └── category.py      # Category model
    │   ├── customer/
    │   │   ├── customer.py      # Customer model
    │   │   └── address.py       # Address model
    │   ├── order/
    │   │   ├── cart.py          # Cart model
    │   │   └── cart_item.py     # CartItem model
    │   └── staff/
    │       └── staff.py         # Staff model
    ├── controllers/
    │   ├── book/
    │   │   └── book_dao.py      # BookDAO - updateBook()
    │   ├── customer/
    │   │   └── customer_dao.py  # CustomerDAO - register(), viewCart()
    │   ├── order/
    │   │   └── order_dao.py     # OrderDAO
    │   └── staff/
    │       └── staff_dao.py     # StaffDAO - Nhập sách vào kho
    ├── templates/
    │   ├── base.html
    │   ├── home.html
    │   ├── books/
    │   ├── customers/
    │   ├── orders/
    │   └── staff/
    ├── urls/
    │   ├── book_urls.py
    │   ├── customer_urls.py
    │   ├── order_urls.py
    │   └── staff_urls.py
    └── views/
        ├── book_views.py
        ├── customer_views.py
        ├── order_views.py
        └── staff_views.py
```

## DAO Pattern (theo thiết kế UML)

### Controllers (DAO)

1. **CustomerDAO** (`store/controllers/customer/customer_dao.py`)
   - `register()` - Đăng ký khách hàng mới
   - `viewCart()` - Xem giỏ hàng

2. **OrderDAO** (`store/controllers/order/order_dao.py`)
   - Quản lý giỏ hàng và đơn hàng

3. **BookDAO** (`store/controllers/book/book_dao.py`)
   - `updateBook()` - Cập nhật thông tin sách

4. **StaffDAO** (`store/controllers/staff/staff_dao.py`)
   - Quản lý nhân viên
   - **Nhập sách vào kho** - Chức năng mới cho nhân viên

### Models (theo UML)

- **Customer**: id, name, email, password
- **Address**: num, street, city
- **Cart**: id, customer_id, created_at + addToCart()
- **CartItem**: id, cart_id, book_id, quantity
- **Book**: id, title, author, stock, price + updateBook()
- **Category**: type
- **Staff**: id, name, email, password, role

## Chức năng

### Khách hàng
- Đăng ký / Đăng nhập
- Xem danh sách sách
- Thêm sách vào giỏ hàng
- Xem giỏ hàng
- Thanh toán

### Nhân viên (Staff)
- Đăng ký / Đăng nhập nhân viên
- Dashboard quản lý
- **Nhập sách vào kho** - Tăng số lượng stock
- Thêm sách mới vào kho
- Xem sách sắp hết hàng
- Báo cáo tồn kho

## Cài đặt

1. **Tạo database MySQL:**
```sql
CREATE DATABASE bookstore_ver2 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. **Cấu hình .env** (tại thư mục `bookstore/`):
```env
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
```

3. **Chạy migrations:**
```bash
cd ver2
python manage.py makemigrations store
python manage.py migrate
```

4. **Tạo dữ liệu mẫu:**
```bash
python manage.py seed_data
```

5. **Chạy server:**
```bash
python manage.py runserver 8004
```

6. **Truy cập:**
- Khách hàng: http://localhost:8004/
- Nhân viên: http://localhost:8004/staff/

## Tài khoản mẫu (sau khi seed_data)

**Nhân viên:**
- Admin: `admin@bookstore.com` / `admin123`
- Warehouse: `warehouse@bookstore.com` / `warehouse123`
