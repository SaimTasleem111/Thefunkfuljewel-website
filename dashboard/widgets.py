from django import forms
from django.utils.html import format_html
from django.utils.safestring import mark_safe


class CheckboxSelectMultipleCategories(forms.CheckboxSelectMultiple):
    """Custom checkbox widget for categories with better UI/UX"""
    
    def __init__(self, attrs=None):
        default_attrs = {'class': 'category-checkbox-widget'}
        if attrs:
            default_attrs.update(attrs)
        super().__init__(attrs=default_attrs)
    
    def render(self, name, value, attrs=None, renderer=None):
        if value is None:
            value = []
        if not isinstance(value, (list, tuple)):
            value = [value]
        
        final_attrs = self.build_attrs(self.attrs, attrs)
        output = ['<div class="category-checkbox-container">']
        
        # Get all categories
        from .models import Category
        categories = Category.objects.all().order_by('name')
        
        # Group by parent categories
        main_categories = categories.filter(parent__isnull=True)
        
        # Convert to list of integers for comparison
        selected_ids = []
        if value:
            for v in value:
                try:
                    selected_ids.append(int(v))
                except (ValueError, TypeError):
                    pass
        
        for category in categories:
            # Determine if it's a subcategory FIRST (before using it)
            indent_class = 'subcategory' if category.parent else 'main-category'
            indent_style = 'margin-left: 20px;' if category.parent else ''
            
            checkbox_id = f"{final_attrs['id']}_{category.id}"
            checked = 'checked' if category.id in selected_ids else ''
            
            # Add checked class to container for styling
            container_class = f"category-checkbox-item {indent_class}"
            if checked:
                container_class += " checked"
            
            checkbox_html = format_html(
                '<div class="{}" style="{}">'
                '<input type="checkbox" name="{}" value="{}" id="{}" {} class="category-checkbox-input">'
                '<label for="{}" class="category-checkbox-label">{}</label>'
                '</div>',
                container_class,
                indent_style,
                name,
                category.id,
                checkbox_id,
                checked,
                checkbox_id,
                category.name
            )
            output.append(checkbox_html)
        
        output.append('</div>')
        return mark_safe('\n'.join(output))

