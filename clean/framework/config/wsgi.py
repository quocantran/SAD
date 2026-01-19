"""
WSGI config for Clean Architecture Bookstore
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'framework.config.settings')

application = get_wsgi_application()
