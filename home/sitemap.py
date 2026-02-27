# home/sitemap.py
from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from dashboard.models import Product, Category   # models used in this repo

class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        # list any static view names (url names) you want in sitemap
        return ['home', 'about', 'contact', 'terms', 'privacy', 'shop']

    def location(self, item):
        return reverse(item)

class ProductSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.9

    def items(self):
        return Product.objects.all()

    def lastmod(self, obj):
        return getattr(obj, 'updated_at', None)

class CategorySitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        return Category.objects.all()
