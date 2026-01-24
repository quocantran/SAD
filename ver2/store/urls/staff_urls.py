"""
Staff URLs - Các route liên quan đến nhân viên và quản lý kho
"""
from django.urls import path
from store.views import staff_views

app_name = 'staff'

urlpatterns = [
    path('', staff_views.dashboard, name='dashboard'),
    path('login/', staff_views.staff_login, name='login'),
    path('logout/', staff_views.staff_logout, name='logout'),
    
    # Quản lý kho - CRUD sách
    path('inventory/', staff_views.inventory_list, name='inventory_list'),
    path('inventory/import/<int:book_id>/', staff_views.import_book, name='import_book'),
    path('inventory/add-book/', staff_views.add_new_book, name='add_new_book'),
    path('inventory/edit-book/<int:book_id>/', staff_views.edit_book, name='edit_book'),
    path('inventory/delete-book/<int:book_id>/', staff_views.delete_book, name='delete_book'),
    path('inventory/low-stock/', staff_views.low_stock_books, name='low_stock'),
    path('inventory/report/', staff_views.inventory_report, name='report'),
    
    # Quản lý nhân viên (chỉ Admin)
    path('employees/', staff_views.staff_list, name='staff_list'),
    path('employees/add/', staff_views.add_staff, name='add_staff'),
    path('employees/edit/<int:staff_id>/', staff_views.edit_staff, name='edit_staff'),
    path('employees/delete/<int:staff_id>/', staff_views.delete_staff, name='delete_staff'),
    
    # Quản lý đơn hàng
    path('orders/', staff_views.order_list, name='order_list'),
    path('orders/<int:order_id>/', staff_views.order_detail, name='order_detail'),
    path('orders/<int:order_id>/update-status/', staff_views.update_order_status, name='update_order_status'),
]
