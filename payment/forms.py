from django import forms
from .models import Address,Payment
from django.core.exceptions import ValidationError
# Create your forms here.

class AddressForm(forms.ModelForm):
    class Meta:
        model = Address
        fields = ['first_name', 'last_name', 'phone', 'email', 'country', 'city', 'postal_code', 'apartment', 'address', 'account_create', 'terms_accepted', 'method']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your first name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your last name'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your phone number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email address'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your country'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your city'}),
            'postal_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter postal code'}),
            'apartment': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apartment, suite, etc. (optional)'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': '3', 'placeholder': 'Enter your street address'}),
            'account_create': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'terms_accepted': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'method': forms.RadioSelect(attrs={'class': 'payment-method-radio'}),
        }
    def clean_terms_accepted(self):
        value = self.cleaned_data.get('terms_accepted')
        if not value:
            raise ValidationError("Please accept the terms and conditions.")
        return value