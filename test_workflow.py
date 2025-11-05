#!/usr/bin/env python
"""Test the complete billing workflow"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'billing_site.settings')
django.setup()

from billing.models import Product, Bill
from django.core.mail import send_mail
from django.conf import settings

print("=" * 60)
print("TESTING BILLING SYSTEM WORKFLOW")
print("=" * 60)

# Test 1: Check Products
print("\n1. Checking Products...")
products = Product.objects.all()
print(f"   Found {products.count()} products:")
for p in products:
    print(f"   - {p.name}: ₹{p.unit_price} ({p.shop_address})")

# Test 2: Check Bills
print("\n2. Checking Bills...")
bills = Bill.objects.all().order_by('-created_at')[:5]
print(f"   Found {bills.count()} recent bills:")
for b in bills:
    print(f"   - Bill #{b.pk}: {b.product_name} x{b.quantity} = ₹{b.total} (Email: {b.email or 'None'})")

# Test 3: Check Email Settings
print("\n3. Checking Email Configuration...")
print(f"   Backend: {settings.EMAIL_BACKEND}")
print(f"   Host: {settings.EMAIL_HOST}")
print(f"   Port: {settings.EMAIL_PORT}")
print(f"   User: {settings.EMAIL_HOST_USER}")
print(f"   Password Set: {bool(settings.EMAIL_HOST_PASSWORD)}")

# Test 4: Test Email Sending
print("\n4. Testing Email Functionality...")
try:
    send_mail(
        'Test Email from Billing System',
        'This is a test email to verify the system is working.',
        settings.EMAIL_HOST_USER,
        [settings.EMAIL_HOST_USER],
        fail_silently=False,
    )
    print("   ✓ Email sent successfully!")
except Exception as e:
    print(f"   ✗ Email failed: {str(e)}")

# Test 5: Check Static Files
print("\n5. Checking Static Files...")
pdf_dir = os.path.join("billing", "static", "billing", "pdfs")
if os.path.exists(pdf_dir):
    pdf_files = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]
    print(f"   Found {len(pdf_files)} PDF files")
else:
    print(f"   PDF directory doesn't exist yet")

print("\n" + "=" * 60)
print("WORKFLOW TEST COMPLETE")
print("=" * 60)
