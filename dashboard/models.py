from django.db import models
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


# ================= NAVBAR MODEL ==================
class navbar(models.Model):
    name = models.CharField(max_length=100)
    number = models.CharField(max_length=20)
    email = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# ================= BANNER MODEL ==================
class banner(models.Model):
    image = models.ImageField(upload_to='banner/')
    name = models.CharField(max_length=100)
    title = models.CharField(max_length=150)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# ================= SERVICES MODEL ==================
class services(models.Model):
    icon = models.CharField(max_length=100)
    name = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# ================= LANDING PAGE MODEL ==================
class landingPage(models.Model):
    type = models.CharField(max_length=100)
    title = models.CharField(max_length=150)
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


# ================= CATEGORY MODEL ==================
class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='subcategories',
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Categories"
        unique_together = ('name', 'parent')

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Category.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)


# ================= PRODUCT MODEL (UPGRADED) ==================
class Product(models.Model):
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('draft', 'Draft'),
    )

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    sku = models.CharField(max_length=50, unique=True, blank=True, null=True)
    brand = models.CharField(max_length=100, default="The Funkful Jewel")
    size = models.CharField(max_length=50, default="Adjustable", blank=True)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.IntegerField(default=10)
    categories = models.ManyToManyField(
        Category,
        related_name='products',
        blank=True,
        help_text="Select multiple categories for this product"
    )
    tags = models.CharField(max_length=255, blank=True, help_text="Comma-separated tags")
    meta_title = models.CharField(max_length=255, blank=True, null=True)
    meta_description = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to='product/', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def stock_status(self):
        return "In Stock" if self.quantity > 0 else "Out of Stock"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.sku:
            self.sku = f"TFJ-{Product.objects.count() + 1:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# ================= PRODUCT GALLERY ==================
class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='gallery')
    image = models.ImageField(upload_to='product/gallery/')
    alt_text = models.CharField(max_length=255, blank=True, null=True, help_text="SEO-friendly alt text for image (auto-generated if empty)")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.product.name}"
    
    def get_alt_text(self):
        """Return alt text or auto-generate from product name"""
        if self.alt_text:
            return self.alt_text
        return f"{self.product.name} – Waterproof & Tarnish-Free Jewelry by The Funkful Jewel"


# ================= NOTIFICATION MODEL ==================
class Notification(models.Model):
    NOTIFICATION_CHOICES = [
        ('order_placed', 'Order Placed'),
        ('order_shipped', 'Order Shipped'),
        ('system', 'System Notification'),
    ]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    message = models.TextField()
    notification_type = models.CharField(max_length=55, choices=NOTIFICATION_CHOICES)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    content_type = models.ForeignKey(ContentType, on_delete=models.SET_NULL, null=True, blank=True)
    object_id = models.PositiveIntegerField(null=True, blank=True)
    related_object = GenericForeignKey('content_type', 'object_id')

    def __str__(self):
        return f"{self.notification_type} - {self.message[:30]}"
