from django.contrib import admin
from .models import Bill, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'unit_price', 'shop_address', 'created_at')
    search_fields = ('name',)
    readonly_fields = ('created_at',)


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'total', 'email', 'created_at')
    readonly_fields = ('created_at',)
