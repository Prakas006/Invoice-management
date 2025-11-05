from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('', views.index, name='index'),
    path('bills/', views.bill_list, name='list'),
    path('bills/<int:pk>/', views.bill_detail, name='detail'),
    path('bills/<int:pk>/pdf/', views.bill_pdf, name='pdf'),
    path('bills/<int:pk>/delete/', views.bill_delete, name='delete'),
    path('products/', views.product_list, name='products'),
    path('products/add/', views.product_add, name='product_add'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('test-email/', views.test_email, name='test_email'),
]
