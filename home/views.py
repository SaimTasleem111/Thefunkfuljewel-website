from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.models import User
from django.shortcuts import render
from shop.models import Product, Category
from django.core.paginator import Paginator
# Forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .forms import SignUpForm, loginForm
from shop.models import Product

from .models import BlogPost
from django.shortcuts import get_object_or_404

# 🏠 Home Page
def home(request):
    products = Product.objects.all()[:8]  # Show your first 8 jewelry items
    return render(request, 'home/index.html', {'products': products})

# ℹ️ About Page
def about(request):
    return render(request, 'home/pages/about/about.html')


# 📞 Contact Page
def contact(request):
    return render(request, 'home/pages/contact/contact.html')


# 🔑 Login View
def login(request):
    # Redirect if already logged in
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('admin_dashboard')
        else:
            return redirect('home')
    
    if request.method == 'POST':
        form = loginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                auth_login(request, user)
                messages.success(request, 'Welcome back!')
                # Redirect admins to dashboard, customers to home
                if user.is_superuser:
                    return redirect('admin_dashboard')
                else:
                    # Check for next parameter for customers
                    next_url = request.GET.get('next', 'home')
                    return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = loginForm()
    return render(request, 'home/pages/auth/login.html', {'form': form})


# 🧾 Register View
def register(request):
    # Redirect if already logged in
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                form.save()
                username = form.cleaned_data.get('username')
                password = form.cleaned_data.get('password1')
                user = authenticate(username=username, password=password)
                auth_login(request, user)
                messages.success(request, f'🎉 Welcome {user.username}! Your account has been created successfully. You are now logged in.')
                # Redirect to home page for customers
                return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'home/pages/auth/register.html', {'form': form})


# 🚪 Logout
def logout_view(request):
    auth_logout(request)
    messages.info(request, "You've been logged out successfully.")
    return redirect('home')


# 👤 User Account Page
from django.contrib.auth.decorators import login_required
from payment.models import Order

@login_required
def account(request):
    # Get user's recent orders
    orders = Order.objects.filter(user=request.user).order_by('-created_at')[:10]
    
    context = {
        'orders': orders,
        'user': request.user,
    }
    return render(request, 'home/pages/account/account.html', context)


# 🛡️ Privacy Policy Page
def privacy_policy(request):
    return render(request, 'home/pages/privacy/privacy.html')


# ⚖️ Terms & Conditions Page
def terms_conditions(request):
    return render(request, 'home/pages/terms/terms.html')

def shipping_policy(request):
    return render(request, 'home/pages/policies/shipping_policy.html')

def return_policy(request):
    return render(request, 'home/pages/policies/return_policy.html')

# ✍️ Blog List View
def blog(request):
    posts = BlogPost.objects.all()
    return render(request, 'home/pages/blog/blog.html', {'posts': posts})


# 📄 Blog Detail View
def blog_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug)
    return render(request, 'home/pages/blog/blog_detail.html', {'post': post})


# 🛍️ Shop Page (with Price Filter)
def shop(request):
    products = Product.objects.all().order_by('-id')
    category_data = Category.objects.all()

    # --- PRICE FILTER ---
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    if min_price and max_price:
        products = products.filter(price__gte=min_price, price__lte=max_price)
    elif min_price:
        products = products.filter(price__gte=min_price)
    elif max_price:
        products = products.filter(price__lte=max_price)

    # --- PAGINATION ---
    paginator = Paginator(products, 9)  # 9 products per page
    page_number = request.GET.get('page')
    products_page = paginator.get_page(page_number)

    context = {
        'products': products_page,
        'category_data': category_data,
        'selected_min_price': min_price or '',
        'selected_max_price': max_price or '',
    }
    return render(request, 'shop/shop.html', context)