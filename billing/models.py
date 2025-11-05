from django.db import models


class Product(models.Model):
    """Pre-defined product with name, price, and shop address"""
    name = models.CharField(max_length=200, unique=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    shop_address = models.CharField(max_length=400)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} — ₹{self.unit_price}"
    
    class Meta:
        ordering = ['name']


class Bill(models.Model):
    product_name = models.CharField(max_length=200)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    shop_address = models.CharField(max_length=400, blank=True)
    customer_name = models.CharField(max_length=200, blank=True, help_text='Customer name')
    email = models.EmailField(max_length=254, blank=True, help_text='Email address to send the bill')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text='Subtotal before discount')
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text='Discount percentage')
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text='Discount amount')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product_name} — {self.total} ({self.created_at:%Y-%m-%d})"


class BillItem(models.Model):
    """Individual items in a bill - for multiple products per bill"""
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='items')
    product_name = models.CharField(max_length=200)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    
    def __str__(self):
        return f"{self.product_name} x{self.quantity}"
    
    class Meta:
        ordering = ['id']

