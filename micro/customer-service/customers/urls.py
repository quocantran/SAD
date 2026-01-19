from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('customers/<int:customer_id>/', views.CustomerDetailView.as_view(), name='customer_detail'),
    path('customers/<int:customer_id>/validate/', views.CustomerValidateView.as_view(), name='customer_validate'),
]
