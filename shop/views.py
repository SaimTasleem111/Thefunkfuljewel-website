# shop/views.py

from django.shortcuts import render, get_object_or_404
from dashboard.models import Category, Product
from django.db.models import Q
from django.core.paginator import Paginator
from shop.services.shop_services import ShopServices
import re

# helper: clean a price string like "1,800", "PKR 1,800.00", "1800" -> float
def _clean_price(value):
    if value is None:
        return None
    value = str(value).strip()
    if value == "":
        return None
    # remove currency symbols, spaces, commas and weird quotes
    cleaned = re.sub(r"[^\d.\-]", "", value.replace("“", "").replace("”", ""))
    if cleaned == "" or cleaned == "." or cleaned == "-":
        return None
    try:
        return float(cleaned)
    except (ValueError, TypeError):
        return None


# 🛍️ SHOP PAGE (PKR filtering + pagination + category filter by id or slug)
def shop(request):
    # base queryset - prefetch categories (ManyToManyField)
    products_qs = Product.objects.all().prefetch_related('categories').order_by('-id')

    # price filter (safe)
    raw_min = request.GET.get('min_price')
    raw_max = request.GET.get('max_price')
    min_price = _clean_price(raw_min)
    max_price = _clean_price(raw_max)

    if min_price is not None and max_price is not None:
        products_qs = products_qs.filter(price__gte=min_price, price__lte=max_price)
    elif min_price is not None:
        products_qs = products_qs.filter(price__gte=min_price)
    elif max_price is not None:
        products_qs = products_qs.filter(price__lte=max_price)

    # category filter: accept numeric id OR slug string (using ManyToManyField)
    category_param = request.GET.get('category')
    if category_param:
        # try numeric id first
        if str(category_param).isdigit():
            products_qs = products_qs.filter(Q(categories__id=int(category_param)) | Q(categories__parent_id=int(category_param)))
        else:
            # treat as slug (e.g. /shop/?category=earrings)
            products_qs = products_qs.filter(Q(categories__slug=category_param) | Q(categories__parent__slug=category_param))

    # pagination (9 per page)
    paginator = Paginator(products_qs, 9)
    page_number = request.GET.get('page')
    products_page = paginator.get_page(page_number)

    # build nested category data for sidebar
    top_categories = Category.objects.filter(parent__isnull=True).prefetch_related('subcategories').order_by('-id')
    category_data = []
    for cat in top_categories:
        cat_data = {
            'id': cat.id,
            'name': cat.name,
            'slug': getattr(cat, 'slug', None),
            'parent': cat.parent.id if cat.parent else None,
            'sub_count': cat.subcategories.count(),
            'sub_categories': []
        }
        for sub_cat in cat.subcategories.all().order_by('-id'):
            cat_data['sub_categories'].append({
                'id': sub_cat.id,
                'name': sub_cat.name,
                'slug': getattr(sub_cat, 'slug', None),
                'parent': sub_cat.parent.id if sub_cat.parent else None
            })
        category_data.append(cat_data)

    context = {
        'category_data': category_data,
        'products': products_page,
        # send back original raw inputs so the form keeps what user typed
        'selected_min_price': raw_min if raw_min is not None else '',
        'selected_max_price': raw_max if raw_max is not None else '',
        'selected_category': category_param if category_param else '',
    }
    return render(request, 'shop/shop.html', context)


# 🪞 PRODUCT DETAIL PAGE
def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    # Get gallery images with SEO alt text
    gallery_images = product.gallery.all() if hasattr(product, 'gallery') else []
    context = {
        'product': product,
        'gallery_images': gallery_images,
    }
    return render(request, 'shop/product_detail.html', context)


# 🧭 CATEGORY PRODUCT VIEW (falls back to ShopServices if your project uses it)
def category_products(request, slug):
    # If you rely on ShopServices for advanced logic, keep using it:
    try:
        shop_service = ShopServices()
        success, message, products = shop_service.get_category_products(request, slug)
        if not success:
            # message expected to be a context dict
            return render(request, 'shop/shop.html', message)
    except Exception:
        # Fallback: simple category filter (handles "all-products" slug)
        if slug == "all-products":
            products_qs = Product.objects.all().order_by('-id')
        else:
            category = get_object_or_404(Category, slug=slug)
            products_qs = Product.objects.filter(categories=category).order_by('-id')

        paginator = Paginator(products_qs, 12)
        page_number = request.GET.get('page')
        products = paginator.get_page(page_number)

    # build category_data same as shop view
    top_categories = Category.objects.filter(parent__isnull=True).prefetch_related('subcategories').order_by('-id')
    category_data = []
    for cat in top_categories:
        cat_data = {
            'id': cat.id,
            'name': cat.name,
            'slug': getattr(cat, 'slug', None),
            'parent': cat.parent.id if cat.parent else None,
            'sub_count': cat.subcategories.count(),
            'sub_categories': []
        }
        for sub_cat in cat.subcategories.all().order_by('-id'):
            cat_data['sub_categories'].append({
                'id': sub_cat.id,
                'name': sub_cat.name,
                'slug': getattr(sub_cat, 'slug', None),
                'parent': sub_cat.parent.id if sub_cat.parent else None
            })
        category_data.append(cat_data)

    context = {
        'products': products,
        'category_data': category_data,
        'selected_category': slug,
    }
    return render(request, 'shop/shop.html', context)
