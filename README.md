# 📚 Bookstore Project - 3 Architecture Versions

Dự án Bookstore được triển khai với 3 kiến trúc khác nhau để so sánh và học tập.

## 🏗️ Các phiên bản

| Version | Folder | Port | Database |
|---------|--------|------|----------|
| **A. Monolith** | `monolith/` | 8000 | bookstore |
| **B. Clean Architecture** | `clean/` | 8000 | bookstore_clean |
| **C. Microservices** | `micro/` | 8000-8003 | bookstore_customer, bookstore_book, bookstore_cart, bookstore_gateway |

## ⚙️ Yêu cầu

- Python 3.10+
- MySQL 8.0+
- pip (Python package manager)

## 📦 Cài đặt Dependencies

```bash
pip install django mysqlclient requests django-cors-headers djangorestframework python-dotenv
```

## 🔧 Cấu hình Database

### 1. Tạo databases trong MySQL
```bash
mysql -u root -p < create_databases.sql
```

### 2. Cấu hình Environment Variables

Copy file `.env.example` và sửa thông tin:
```bash
cp .env.example .env
```

Nội dung file `.env`:
```env
DB_NAME=bookstore
DB_USER=root
DB_PASSWORD=your_password_here
DB_HOST=localhost
DB_PORT=3306
```

**Cách set biến môi trường:**

**Windows (PowerShell):**
```powershell
$env:DB_PASSWORD="your_password"
```

**Windows (CMD):**
```cmd
set DB_PASSWORD=your_password
```

**Linux/Mac:**
```bash
export DB_PASSWORD="your_password"
```

> ⚠️ **Lưu ý**: Mỗi version cần set `DB_NAME` khác nhau:
> - Monolith: `DB_NAME=bookstore`
> - Clean: `DB_NAME=bookstore_clean`
> - Micro customer-service: `DB_NAME=bookstore_customer`
> - Micro book-service: `DB_NAME=bookstore_book`
> - Micro cart-service: `DB_NAME=bookstore_cart`

---

## 🅰️ Version A - Monolith

### Cấu trúc
```
monolith/
├── accounts/       # Đăng ký, đăng nhập
├── books/          # Quản lý sách
├── cart/           # Giỏ hàng
├── config/         # Settings Django
├── templates/      # HTML templates
```

### Chạy
```bash
cd monolith

# Tạo migrations và tables
python manage.py makemigrations accounts books cart
python manage.py migrate

# Seed data
python manage.py seed_books

# Run server
python manage.py runserver 8000
```

**URL:** http://localhost:8000

---

## 🅱️ Version B - Clean Architecture

### Cấu trúc
```
clean/
├── domain/             # Entities, Business Rules
│   ├── entities.py     # Customer, Book, Cart dataclasses
│   └── exceptions.py   # Business exceptions
├── usecases/           # Application Logic
│   ├── customer_usecases.py
│   ├── book_usecases.py
│   └── cart_usecases.py
├── interfaces/         # Abstract Interfaces
│   └── repositories.py
├── infrastructure/     # External Implementations
│   ├── repositories.py # Django ORM implementations
│   └── password_hasher.py
├── framework/          # Django Framework Layer
│   ├── accounts/
│   ├── books/
│   ├── cart/
│   ├── config/
│   └── templates/
```

### Đặc điểm Clean Architecture
- **Domain Layer**: Không phụ thuộc framework
- **Use Cases**: Chứa business logic
- **Interfaces**: Abstract repositories
- **Infrastructure**: Implement repositories với Django ORM
- **Framework**: Django views, urls, templates

### Chạy
```bash
cd clean

# Tạo migrations và tables
python manage.py makemigrations accounts books cart
python manage.py migrate

# Seed data
python manage.py seed_books

# Run server
python manage.py runserver 8000
```

**URL:** http://localhost:8000

---

## 🅲️ Version C - Microservices

### Cấu trúc
```
micro/
├── customer-service/   # Port 8001 - Quản lý Customer
│   ├── customers/
│   └── config/
├── book-service/       # Port 8002 - Quản lý Books
│   ├── books/
│   └── config/
├── cart-service/       # Port 8003 - Quản lý Cart
│   ├── carts/
│   └── config/
├── gateway/            # Port 8000 - API Gateway + Web UI
│   ├── web/
│   └── config/
```

### Đặc điểm Microservices
- **Mỗi service** có database riêng
- **REST API** communication
- **Gateway** aggregates các services
- **Stateless** services (except sessions in gateway)

### Chạy (cần 4 terminals)

**Terminal 1 - Customer Service:**
```bash
cd micro/customer-service
python manage.py makemigrations customers
python manage.py migrate
python manage.py runserver 8001
```

**Terminal 2 - Book Service:**
```bash
cd micro/book-service
python manage.py makemigrations books
python manage.py migrate
python manage.py seed_books
python manage.py runserver 8002
```

**Terminal 3 - Cart Service:**
```bash
cd micro/cart-service
python manage.py makemigrations cart
python manage.py migrate
python manage.py runserver 8003
```

**Terminal 4 - Gateway:**
```bash
cd micro/gateway
python manage.py migrate
python manage.py runserver 8000
```

**URL:** http://localhost:8000

### API Endpoints

| Service | Port | Endpoints |
|---------|------|-----------|
| Customer | 8001 | POST /api/register/, POST /api/login/, GET /api/customers/{id}/ |
| Book | 8002 | GET /api/books/, GET /api/books/{id}/ |
| Cart | 8003 | GET /api/cart/{customer_id}/, POST /api/cart/add/, PUT /api/cart/items/{id}/, DELETE /api/cart/items/{id}/remove/ |
| Gateway | 8000 | Web UI (calls other services) |

---

---

## 🔐 Chức năng

Cả 3 version đều có cùng chức năng:
1. ✅ Đăng ký tài khoản
2. ✅ Đăng nhập
3. ✅ Xem danh sách sách
4. ✅ Tìm kiếm và sắp xếp sách
5. ✅ Thêm sách vào giỏ hàng
6. ✅ Xem giỏ hàng
7. ✅ Tăng/giảm số lượng
8. ✅ Xóa sản phẩm khỏi giỏ
9. ✅ Xóa toàn bộ giỏ hàng

---

## 📝 Ghi chú

- **Password**: Được hash bằng Django's `make_password`
- **Session**: Lưu trữ customer_id sau đăng nhập
- **CORS**: Được cấu hình cho microservices
- **Navbar**: Hiển thị số lượng items trong giỏ hàng


