from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import  login as auth_login, logout as auth_logout
from .models import (navbar, banner, services, Category, Product )
from payment.models import Order
from .forms import (navbarForm, bannerForm, servicesForm, CategoryForm, productForm)
from django.db.models import Count
from dashboard.services.orders_services import OrdersServices
from .services.dashboard_services import DashboardServices, DashboardChartsServices
from django_datatables_view.base_datatable_view import BaseDatatableView
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from dashboard.models import Notification
from django.db.models import Q
from django.contrib.humanize.templatetags.humanize import intcomma
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
import json
from django.conf import settings
from openai import OpenAI

# Create your views here.

def is_admin(user):
    return user.is_superuser

def is_vendor(user):
    return not user.is_superuser

@login_required
@user_passes_test(is_admin)
def vendor_dashboard(request):
    # Only admins can access dashboard - redirect to admin dashboard
        return redirect('admin_dashboard')
    
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    
    dashboard_services= DashboardServices()
    data= dashboard_services.get_cards()   
    context={
        'data':data
    }
    return render(request, 'dashboard/admin_dashboard.html',context)

@login_required
@user_passes_test(is_admin)
def user_dashboard(request):
    # Only admins can access dashboard - redirect to admin dashboard
    return redirect('admin_dashboard')

def logout(request):
    auth_logout(request)
    messages.success(request, 'You have been logged out')
    return redirect('home')

### Navbar Section ###

@login_required
@user_passes_test(is_admin)
def navbar_create(request):
    data,created = navbar.objects.get_or_create(id=1)
    if request.method == "POST":
        form= navbarForm(request.POST,instance=data)
        if form.is_valid():
            form.save()
            messages.success(request, "Nav-Bar Data Updated")
            return redirect('vendor_dashboard')
    else:
        form= navbarForm(instance=data)
    context={
        'form':form
    }
    return render(request, 'dashboard/admin_pages/navbar/create.html', context)

### Navbar Section End ###

### Notification Section ###
@login_required
@user_passes_test(is_admin)
def notification_redirect_view(request, pk):
    try:
        notification = get_object_or_404(Notification, pk=pk)
        notification.is_read = True
        notification.save()
        return redirect(notification.related_object.get_absolute_url())
    except Exception as e:
        messages.error(request, f"Error: {e}")
        return redirect('admin_dashboard')
### Notification Section End ###

### Dashboard Section ###
@login_required
@user_passes_test(is_admin)
def order_chart_data(request):
    dashboard_charts= DashboardChartsServices()
    orders_charts= dashboard_charts.get_chats()
    context={
        'orders_charts':orders_charts
    }
    return JsonResponse(context['orders_charts'], safe=False)

@login_required
@user_passes_test(is_admin)
def weekly_chart_data(request):
    dashboard_charts= DashboardChartsServices()
    orders_charts= dashboard_charts.get_orders_weekly_chart_data()
    context={
        'orders_charts':orders_charts
    }
    return JsonResponse(context['orders_charts'], safe=False)
### Dashboard Section End ###


### Banner Section ###
@login_required
@user_passes_test(is_admin)
def banner_create(request):
    if request.method == "POST":
        form= bannerForm(request.POST, request.FILES )
        if form.is_valid():
            form.save()
            messages.success(request, "Banner Data Created")
            return redirect('vendor_dashboard')
    else:
        form= bannerForm()
    context={
        'form':form
    }
    return render(request, 'dashboard/admin_pages/banner/create.html', context)

@login_required
@user_passes_test(is_admin)
def banner_list(request):
    data = banner.objects.all()
    context={
        'data':data
    }
    return render(request, 'dashboard/admin_pages/banner/list.html', context)

@login_required
@user_passes_test(is_admin)
def banner_update(request, pk):
    data = get_object_or_404(banner, pk=pk)
    if request.method == "POST":
        form= bannerForm(request.POST, request.FILES, instance=data)
        if form.is_valid():
            form.save()
            messages.success(request, "Banner Data Updated")
            return redirect('banner_list')
    else:
        form= bannerForm(instance=data)
    context={
        'form':form
    }
    return render(request, 'dashboard/admin_pages/banner/create.html', context)

@login_required
@user_passes_test(is_admin)
def banner_delete(request, pk):
    data = get_object_or_404(banner, pk=pk)
    data.delete()
    messages.success(request, "Banner Data Deleted")
    return redirect('banner_list')
### Banner Section End ###

### Services Section ###
@login_required
@user_passes_test(is_admin)
def services_create(request):
    if request.method == "POST":
        form= servicesForm(request.POST, request.FILES )
        if form.is_valid():
            form.save()
            messages.success(request, "Services Data Created")
            return redirect('vendor_dashboard')
    else:
        form= servicesForm()
    context={
        'form':form
    }
    return render(request, 'dashboard/admin_pages/services/create.html', context)


@login_required
@user_passes_test(is_admin)
def services_list(request):
    data = services.objects.all().order_by('-id')
    context={
        'data':data
    }
    return render(request, 'dashboard/admin_pages/services/list.html', context)

@login_required
@user_passes_test(is_admin)
def services_update(request, pk):
    data = get_object_or_404(services, pk=pk)
    if request.method == "POST":
        form= servicesForm(request.POST, request.FILES, instance=data)
        if form.is_valid():
            form.save()
            messages.success(request, "Services Data Updated")
            return redirect('services_list')
    else:
        form= servicesForm(instance=data)
    context={
        'form':form
    }
    return render(request, 'dashboard/admin_pages/services/create.html', context)

@login_required
@user_passes_test(is_admin)
def services_delete(request, pk):
    data = get_object_or_404(services, pk=pk)
    data.delete()
    messages.success(request, "Services Data Deleted")    
    return redirect('services_list')
### Services Section End ###

### Category Section ###
@login_required
@user_passes_test(is_admin)
def category_create(request):
    # Get only main categories (those without a parent) and count sub-categories    
    main_categories = Category.objects.filter(parent__isnull=True) \
        .annotate(sub_count=Count('subcategories')) \
        .order_by('-id')
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category Created')
            return redirect('category_create')
    else:
        form = CategoryForm()
    context = {
        'form': form,
        'button': 'Create',
        'data': main_categories
    }
    return render(request, 'dashboard/admin_pages/category/create.html', context)

@login_required
@user_passes_test(is_admin)
def category_delete(request, pk):
    data = get_object_or_404(Category, pk=pk)
    data.delete()
    messages.success(request, 'Category Deleted')
    return redirect('category_create')

### Categroy  Section End ###

### Product Section ###

# 🤖 AI Product Content Generator API
@csrf_protect
@login_required
@user_passes_test(is_admin)
@require_http_methods(["POST"])
def generate_product_content(request):
    """Generate product content using OpenAI GPT-4o-mini"""
    try:
        data = json.loads(request.body)
        product_title = data.get('title', '').strip()
        
        # Validate product title
        if not product_title:
            return JsonResponse({
                'success': False,
                'error': 'Product title is required'
            }, status=400)
        
        # Initialize OpenAI client
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Create the prompt
        prompt = f"""You are an SEO expert and e-commerce copywriter.

Generate content for the following product title:

{product_title}

Return ONLY valid JSON with keys:
description, tags, meta_title, meta_description.

Requirements:
- description: 100-150 words, user-friendly, e-commerce style
- tags: 5-7 short SEO keywords, comma-separated
- meta_title: max 60 characters, SEO-optimized
- meta_description: max 160 characters, compelling and SEO-friendly

Return ONLY the JSON object, no markdown, no code blocks, no explanations."""

        # Call OpenAI API
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are an SEO expert and e-commerce copywriter. Always return valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        # Extract response content
        content = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        if content.startswith('```json'):
            content = content[7:]
        if content.startswith('```'):
            content = content[3:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        
        # Parse JSON response
        try:
            generated_data = json.loads(content)
        except json.JSONDecodeError:
            # Try to extract JSON from response if wrapped in text
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                generated_data = json.loads(json_match.group())
            else:
                raise ValueError("Invalid JSON response from AI")
        
        # Validate required fields
        required_fields = ['description', 'tags', 'meta_title', 'meta_description']
        for field in required_fields:
            if field not in generated_data:
                generated_data[field] = ''
        
        # Ensure meta_title and meta_description are within limits
        if len(generated_data.get('meta_title', '')) > 60:
            generated_data['meta_title'] = generated_data['meta_title'][:57] + '...'
        
        if len(generated_data.get('meta_description', '')) > 160:
            generated_data['meta_description'] = generated_data['meta_description'][:157] + '...'
        
        return JsonResponse({
            'success': True,
            'data': {
                'description': generated_data.get('description', ''),
                'tags': generated_data.get('tags', ''),
                'meta_title': generated_data.get('meta_title', ''),
                'meta_description': generated_data.get('meta_description', '')
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Error generating content: {str(e)}'
        }, status=500)

@login_required
@user_passes_test(is_admin)
def product_create(request):
    if request.method == "POST":
        form= productForm(request.POST, request.FILES )
        if form.is_valid():
            form.save()
            messages.success(request, "Product Data Created")
            return redirect('product_create')
    else:
        form= productForm()
    context={
        'form':form,
        'button': 'Create',
    }

    return render(request, 'dashboard/admin_pages/product/create.html', context)

class ProductList(BaseDatatableView):
    model = Product
    columns = ['Sno','image', 'title', 'price', 'quantity', 'category', 'created_at', 'updated_at', 'action']
    order_columns = ['id','image', 'name', 'price', 'quantity', 'category', 'created_at', 'updated_at', 'action']
    search_fields = ['name', 'price', 'quantity', 'category__name', 'created_at', 'updated_at']
    def filter_queryset(self, qs):
        search_value = self.request.GET.get('search[value]', None)
        if search_value:
            q = Q()
            for field in self.search_fields:
                q |= Q(**{f"{field}__icontains": search_value})
            qs = qs.filter(q)
            return qs
        return qs
    def render_column(self, row, column):
        if column == 'action':
            return format_html(
                '''
                <a href="{}" class="btn btn-sm btn-primary"><i class="fas fa-pen"></i></a>
                <a href="{}" class="btn btn-sm btn-danger" onclick="return confirm('Are you sure?');">
                    <i class="fas fa-trash"></i>
                </a>
                ''',
                reverse('product_update', args=[row.id]),
                reverse('product_delete', args=[row.id])
            )
        elif column == 'image':
            return format_html(
                '<img src="{}" class="img-thumbnail" width="150" alt="Current Image">', 
                row.image.url
            )
        else:
            return super().render_column(row, column)
    def prepare_results(self, qs):
        """Convert queryset into list of dicts instead of list of lists"""
        data = []
        for index, item in enumerate(qs, start=1):
            data.append({
                'Sno': index,
                'image': self.render_column(item, 'image'),
                'name': item.name,
                'price': f"${item.price:.2f}",
                'quantity': item.quantity,
                'category': item.category.name if item.category else '',
                'created_at': item.created_at.strftime("%Y-%m-%d"),
                'updated_at': item.updated_at.strftime("%Y-%m-%d"),
                'action': self.render_column(item, 'action'),
            })
        return data

@login_required
@user_passes_test(is_admin)
def product_list_page(request):
    return render(request, 'dashboard/admin_pages/product/list.html')

@login_required
@user_passes_test(is_admin)
def product_delete(request, pk):
    data = get_object_or_404(Product, pk=pk)
    data.delete()
    messages.success(request, 'Product Deleted')
    return redirect('product_list')

@login_required
@user_passes_test(is_admin)
def product_update(request, pk):
    data = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form= productForm(request.POST, request.FILES, instance=data)
        if form.is_valid():
            form.save()
            messages.success(request, "Product Data Updated")
            return redirect('product_list')
    else:
        form= productForm(instance=data)
    context={
        'form':form,
        'button': 'Update',
    }
    return render(request, 'dashboard/admin_pages/product/create.html', context)

### Product Section End ###


### Orders Section ###
@login_required
@user_passes_test(is_admin)
def orders_list(request):
    return render(request, 'dashboard/admin_pages/orders/list.html')

class OrdersListData(BaseDatatableView):
    model = Order
    columns = ['Sno', 'order', 'customer', 'status', 'payment', 'total', 'date', 'action']
    order_columns = ['id','', 'order_number', 'address__first_name', 'status', 'address__method', 'total_price', 'created_at', ''] 
    search_fields = ['order_number', 'address__first_name', 'address__email', 'status', 'address__method', 'total_price', 'created_at']
    def filter_queryset(self, qs):
        search_value = self.request.GET.get('search[value]', None)
        if search_value:
            q = Q()
            for field in self.search_fields:
                q |= Q(**{f"{field}__icontains": search_value})
            qs = qs.filter(q)
        return qs


    ## render_column
    def render_column(self, row, column):
        if column == 'action':
            return format_html(
                '''
                <a href="{}" class="btn btn-sm btn-view" title="View Order"><i class="fas fa-eye"></i></a>
                
                ''',
                reverse('order_details', args=[row.order_uuid])
            )
        elif column == 'status':
            return mark_safe(self.render_status(row.status))
        elif column == 'customer':
            return f'{row.address.first_name} <br><small>{row.address.email}</small>'
        elif column == 'payment':
            return row.address.method
        else:
            return super().render_column(row, column)
    def render_status(self, status):
        status = status.lower()
        if status in ['completed', 'complete']:
            return '<span class="status completed">Completed</span>'
        elif status == 'pending':
            return '<span class="status pending">Pending</span>'
        elif status in ['cancelled', 'canceled']:
            return '<span class="status cancelled">Cancelled</span>'
        elif status == 'processing':
            return '<span class="status processing">Processing</span>'
        elif status == 'shipped':
            return '<span class="status shipped">Shipped</span>'
        elif status == 'refunded':
            return '<span class="status refunded">Refunded</span>'
        return f'<span class="status">{status.title()}</span>'
    def prepare_results(self, qs):
        """Convert queryset into list of dicts instead of list of lists"""
        data = []
        for index,item in enumerate(qs, start=1):
            data.append({
                'Sno': index,
                'order': item.order_number,
                'customer': f'{item.address.first_name}<br><small>{item.address.email}</small>',
                'status': self.render_status(item.status),
                'payment': item.address.method,
                'total': f"${item.total_price:.2f}",
                'date': item.created_at.strftime("%Y-%m-%d"),
                'action': self.render_column(item, 'action'),
            })
        return data

@login_required
@user_passes_test(is_admin)
def order_details(request, pk):
    success, message, data = OrdersServices().orders_details(request, pk)
    items= data.items.all()
    count= count = items.values('product').distinct().count()
    if not success:
        messages.error(request, message)
    context={
        'data':data,
        'total_items':count
    }
    return render(request, 'dashboard/admin_pages/orders/details.html', context)
### Orders Section End ###