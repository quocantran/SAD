# Microservices Django Bookstore
# ==============================
# Gồm 3 services độc lập:
# - customer-service: Xử lý đăng ký, đăng nhập
# - book-service: Xử lý danh sách sách
# - cart-service: Xử lý giỏ hàng
# - gateway: API Gateway để tổng hợp các service
#
# Mỗi service có database riêng và communicate qua REST API
