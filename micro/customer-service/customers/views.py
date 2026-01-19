from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.hashers import make_password, check_password
from .models import Customer
from .serializers import CustomerSerializer, RegisterSerializer, LoginSerializer


class RegisterView(APIView):
    """POST /api/register/ - Đăng ký tài khoản"""
    
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            customer = Customer.objects.create(
                name=serializer.validated_data['name'],
                email=serializer.validated_data['email'],
                password=make_password(serializer.validated_data['password'])
            )
            return Response({
                'success': True,
                'message': 'Đăng ký thành công!',
                'customer': CustomerSerializer(customer).data
            }, status=status.HTTP_201_CREATED)
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """POST /api/login/ - Đăng nhập"""
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            try:
                customer = Customer.objects.get(email=serializer.validated_data['email'])
                if check_password(serializer.validated_data['password'], customer.password):
                    return Response({
                        'success': True,
                        'message': f'Xin chào {customer.name}!',
                        'customer': CustomerSerializer(customer).data
                    })
                else:
                    return Response({
                        'success': False,
                        'message': 'Mật khẩu không đúng!'
                    }, status=status.HTTP_401_UNAUTHORIZED)
            except Customer.DoesNotExist:
                return Response({
                    'success': False,
                    'message': 'Email không tồn tại!'
                }, status=status.HTTP_404_NOT_FOUND)
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class CustomerDetailView(APIView):
    """GET /api/customers/<id>/ - Lấy thông tin customer"""
    
    def get(self, request, customer_id):
        try:
            customer = Customer.objects.get(id=customer_id)
            return Response({
                'success': True,
                'customer': CustomerSerializer(customer).data
            })
        except Customer.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Customer không tồn tại!'
            }, status=status.HTTP_404_NOT_FOUND)


class CustomerValidateView(APIView):
    """GET /api/customers/<id>/validate/ - Xác thực customer tồn tại"""
    
    def get(self, request, customer_id):
        exists = Customer.objects.filter(id=customer_id).exists()
        if exists:
            customer = Customer.objects.get(id=customer_id)
            return Response({
                'valid': True,
                'customer': CustomerSerializer(customer).data
            })
        return Response({'valid': False}, status=status.HTTP_404_NOT_FOUND)
