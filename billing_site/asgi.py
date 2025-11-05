"""ASGI config for billing_site project.

It exposes the ASGI callable as a module-level variable named ``application``.

"""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'billing_site.settings')

application = get_asgi_application()
"""ASGI config for billing_site project.

It exposes the ASGI callable as a module-level variable named ``application``.

"""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'billing_site.settings')

application = get_asgi_application()
