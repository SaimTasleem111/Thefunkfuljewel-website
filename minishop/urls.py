"""
URL configuration for minishop project.

The `urlpatterns` list routes URLs to views.
For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps.views import sitemap
from django.views.generic import TemplateView

# ✅ Import sitemaps
from home.sitemap import StaticViewSitemap, ProductSitemap, CategorySitemap

# ✅ Sitemap registry
sitemaps = {
    'static': StaticViewSitemap,
    'products': ProductSitemap,
    'categories': CategorySitemap,
}

urlpatterns = [
    # 🛠️ Admin Panel
    path('admin/', admin.site.urls),

    # 🏠 Core App URLs
    path('', include('home.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('shop/', include('shop.urls')),
    path('cart/', include('cart.urls')),
    path('blog/', include('blog.urls')),
    path('payment/', include('payment.urls')),

    # 🧭 Sitemap (SEO)
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='sitemap'),

    # 🤖 Robots.txt (SEO crawler instructions)
    path(
        'robots.txt',
        TemplateView.as_view(
            template_name='robots.txt',
            content_type='text/plain'
        ),
        name='robots'
    ),

    # ⚖️ Legal Pages (Terms & Privacy)
    # These ensure footer links don’t break even if home.urls changes
    path(
        'terms-and-conditions/',
        TemplateView.as_view(
            template_name='home/pages/terms/terms.html',
            extra_context={'title': 'Terms & Conditions'}
        ),
        name='terms_conditions'
    ),
    path(
        'privacy-policy/',
        TemplateView.as_view(
            template_name='home/pages/privacy/privacy.html',
            extra_context={'title': 'Privacy Policy'}
        ),
        name='privacy_policy'
    ),
path('shop/', include('shop.urls')),
]

# 🖼️ Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
