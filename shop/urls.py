from django.urls import path
from . import views

urlpatterns = [
    path('', views.shop, name='shop'),  # ✅ fixed (root of /shop/)
    path('product/<slug:slug>/detail/', views.product_detail, name='product_detail'),
    path('category/<slug:slug>/', views.category_products, name='category_products'),
path('', views.shop, name='shop'),
]
