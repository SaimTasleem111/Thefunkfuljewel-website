#!/usr/bin/env python
"""
SEO Meta Tags Verification Script
Run this script to verify SEO meta tags are present on product pages
"""

import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'minishop.settings')
django.setup()

from django.test import RequestFactory, Client
from shop.views import product_detail
from dashboard.models import Product
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.auth.middleware import AuthenticationMiddleware
from django.middleware.common import CommonMiddleware

def verify_product_seo(product_slug=None):
    """Verify SEO meta tags for a product"""
    factory = RequestFactory()
    
    # Get a product
    if product_slug:
        try:
            product = Product.objects.get(slug=product_slug)
        except Product.DoesNotExist:
            print(f"❌ Product with slug '{product_slug}' not found!")
            return
    else:
        products = Product.objects.all()[:1]
        if not products:
            print("❌ No products found in database!")
            print("   Please add products first or run: python manage.py seed_products")
            return
        product = products[0]
    
    print(f"\n{'='*60}")
    print(f"🔍 VERIFYING SEO META TAGS FOR PRODUCT")
    print(f"{'='*60}")
    print(f"Product: {product.name}")
    print(f"Slug: {product.slug}")
    print(f"URL: /shop/product/{product.slug}/detail/")
    print(f"{'='*60}\n")
    
    # Use Django test client (easier and more reliable)
    client = Client()
    response = client.get(f'/shop/product/{product.slug}/detail/')
    
    if response.status_code != 200:
        print(f"❌ Error: Page returned status code {response.status_code}")
        print(f"   Make sure the product exists and server is running")
        return
    
    html_content = response.content.decode('utf-8')
    
    # Check for SEO elements
    checks = {
        'Title Tag': '<title>' in html_content and '</title>' in html_content,
        'Meta Description': 'meta name="description"' in html_content,
        'Meta Keywords': 'meta name="keywords"' in html_content,
        'Meta Robots': 'meta name="robots"' in html_content,
        'Canonical URL': 'rel="canonical"' in html_content,
        'Open Graph Title': 'property="og:title"' in html_content,
        'Open Graph Description': 'property="og:description"' in html_content,
        'Open Graph Image': 'property="og:image"' in html_content,
        'Open Graph Type': 'property="og:type"' in html_content and 'product' in html_content,
        'Open Graph URL': 'property="og:url"' in html_content,
        'Twitter Card': 'name="twitter:card"' in html_content,
        'Twitter Title': 'name="twitter:title"' in html_content,
        'Twitter Description': 'name="twitter:description"' in html_content,
        'Twitter Image': 'name="twitter:image"' in html_content,
        'Product Schema (JSON-LD)': '"@type": "Product"' in html_content,
        'Breadcrumb Schema': '"@type": "BreadcrumbList"' in html_content,
        'Favicon': 'rel="icon"' in html_content or 'favicon' in html_content.lower(),
    }
    
    # Print results
    print("📋 SEO META TAGS CHECKLIST:\n")
    all_passed = True
    for check_name, passed in checks.items():
        status = "✅" if passed else "❌"
        print(f"{status} {check_name}")
        if not passed:
            all_passed = False
    
    print(f"\n{'='*60}")
    if all_passed:
        print("✅ ALL SEO META TAGS ARE PRESENT!")
    else:
        print("⚠️  SOME SEO META TAGS ARE MISSING")
    print(f"{'='*60}\n")
    
    # Extract and display actual meta tags
    print("📄 EXTRACTED META TAGS:\n")
    
    # Title
    if '<title>' in html_content:
        title_start = html_content.find('<title>') + 7
        title_end = html_content.find('</title>')
        title = html_content[title_start:title_end].strip()
        print(f"Title: {title}")
    
    # Meta Description
    if 'meta name="description"' in html_content:
        desc_start = html_content.find('meta name="description"')
        desc_line = html_content[desc_start:desc_start+200].split('>')[0]
        if 'content=' in desc_line:
            desc = desc_line.split('content="')[1].split('"')[0]
            print(f"Description: {desc[:100]}...")
    
    # Canonical
    if 'rel="canonical"' in html_content:
        canon_start = html_content.find('rel="canonical"')
        canon_line = html_content[canon_start:canon_start+150].split('>')[0]
        if 'href=' in canon_line:
            canon = canon_line.split('href="')[1].split('"')[0]
            print(f"Canonical: {canon}")
    
    # OG Tags
    og_tags = []
    if 'property="og:title"' in html_content:
        og_start = html_content.find('property="og:title"')
        og_line = html_content[og_start:og_start+150].split('>')[0]
        if 'content=' in og_line:
            og_title = og_line.split('content="')[1].split('"')[0]
            print(f"OG Title: {og_title}")
    
    print(f"\n{'='*60}")
    print("💡 TIP: View the full HTML source in your browser to see all tags")
    print(f"{'='*60}\n")

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Verify SEO meta tags on product pages')
    parser.add_argument('--slug', type=str, help='Product slug to check (optional)')
    args = parser.parse_args()
    
    verify_product_seo(args.slug)

