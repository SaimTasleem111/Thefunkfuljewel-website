from django.contrib import admin
from django.utils.html import format_html
from django import forms
from import_export import resources
from import_export.admin import ImportExportModelAdmin
from .models import Category, Product, ProductImage, navbar, banner, services, landingPage, Notification
from .widgets import CheckboxSelectMultipleCategories

# ========= IMPORT/EXPORT RESOURCES =========
class ProductResource(resources.ModelResource):
    class Meta:
        model = Product
        import_id_fields = ('id', 'sku',)
        fields = (
            'id', 'name', 'sku', 'price', 'quantity', 'categories',
            'size', 'tags', 'meta_title', 'meta_description', 'status'
        )

class CategoryResource(resources.ModelResource):
    class Meta:
        model = Category
        import_id_fields = ('id',)
        fields = ('id', 'name', 'slug', 'parent')

# ========= CATEGORY ADMIN =========
class CategoryAdmin(ImportExportModelAdmin):
    resource_class = CategoryResource
    list_display = ('name', 'parent', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {"slug": ("name",)}

# ========= PRODUCT IMAGES INLINE =========
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image', 'alt_text')
    verbose_name = "Gallery Image"
    verbose_name_plural = "Product Gallery Images"

# ========= PRODUCT ADMIN =========
@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    resource_class = ProductResource
    list_display = ('name', 'sku', 'price', 'quantity', 'brand', 'display_categories', 'status', 'is_featured', 'edit_link')
    
    # ✅ Display categories in list view
    def display_categories(self, obj):
        categories = obj.categories.all()
        if categories:
            return ", ".join([cat.name for cat in categories[:3]])
        return "-"
    display_categories.short_description = "Categories"
    list_filter = ('status', 'brand', 'categories', 'is_featured')
    search_fields = ('name', 'sku', 'tags', 'meta_title')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]
    change_form_template = 'admin/dashboard/product/change_form.html'
    change_list_template = 'admin/dashboard/product/change_list.html'
    
    # ✅ Inline Editing - Edit fields directly from list view
    list_editable = ('price', 'quantity', 'status', 'is_featured')
    
    # ✅ Custom form for better category selection UI
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        form.base_fields['categories'].widget = CheckboxSelectMultipleCategories()
        form.base_fields['categories'].help_text = ""  # Remove default help text
        form.base_fields['categories'].required = False
        return form
    
    # ✅ Custom actions column with Edit and Delete buttons
    def edit_link(self, obj):
        if obj.pk:
            return format_html(
                '<div style="display: flex; gap: 8px; align-items: center;">'
                '<a href="/admin/dashboard/product/{}/change/" class="button" title="Edit Product" '
                'style="background-color: #007bff; color: white; padding: 6px 12px; border-radius: 6px; '
                'text-decoration: none; font-size: 13px; font-weight: 500; display: inline-flex; '
                'align-items: center; gap: 5px; transition: all 0.2s ease; border: none;">'
                '<i class="fas fa-edit"></i> Edit</a>'
                '<a href="/admin/dashboard/product/{}/delete/" class="button" title="Delete Product" '
                'style="background-color: #dc3545; color: white; padding: 6px 12px; border-radius: 6px; '
                'text-decoration: none; font-size: 13px; font-weight: 500; display: inline-flex; '
                'align-items: center; gap: 5px; transition: all 0.2s ease; border: none; cursor: pointer;">'
                '<i class="fas fa-trash"></i> Delete</a>'
                '</div>',
                obj.pk,
                obj.pk
            )
        return "-"
    edit_link.short_description = "Actions"
    edit_link.allow_tags = True
    
    # ✅ Bulk delete action (Django's built-in delete action is enabled by default)
    # The delete action will appear in the action dropdown at the top of the list
    fieldsets = (
        ('Basic Info', {
            'fields': (
                'name', 
                'slug', 
                'sku', 
                'brand', 
                'categories', 
                'status', 
                'is_featured',
                'description',
                'tags',
                'meta_title',
                'meta_description'
            )
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'quantity', 'size')
        }),
        ('Media', {
            'fields': ('image',)
        }),
    )

# ========= OTHER MODELS =========
admin.site.register(Category, CategoryAdmin)
admin.site.register(navbar)
admin.site.register(banner)
admin.site.register(services)
admin.site.register(landingPage)
admin.site.register(Notification)
