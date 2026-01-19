"""
Password Hasher - Infrastructure service for password hashing
"""

from django.contrib.auth.hashers import make_password, check_password


class DjangoPasswordHasher:
    """Django implementation of password hasher"""
    
    def make_password(self, raw_password: str) -> str:
        return make_password(raw_password)
    
    def check_password(self, raw_password: str, hashed_password: str) -> bool:
        return check_password(raw_password, hashed_password)
