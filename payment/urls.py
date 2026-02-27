from django.urls import path
from . import views

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('order-complete/', views.order_complete, name='order_complete'),
    path('success/', views.success, name='success'),
    path('cancel/', views.shop_cancel, name='cancel'),
]