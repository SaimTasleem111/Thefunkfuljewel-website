from django.urls import path, include
from . import views
urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('blog/', views.blog, name='blog'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('account/', views.account, name='account'),
path('shipping-policy/', views.shipping_policy, name='shipping_policy'),
path('return-policy/', views.return_policy, name='return_policy'),
path('blog/', views.blog, name='blog'),

]