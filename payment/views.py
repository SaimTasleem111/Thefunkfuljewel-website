from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from .models import (Address, Order, Payment, OrderItem)
from dashboard.models import Product
from .forms import AddressForm
from cart.services.cart_services import get_user_cart

# Create your views here.
def checkout(request):
    # Get cart items and total
    cart_items, cart_total = get_user_cart(request)

    if not cart_items:  # Check if cart is empty
        messages.error(request, 'Your cart is empty. Please add items to cart before checkout.')
        return redirect('cart')
        
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            terms_accepted = form.cleaned_data.get('terms_accepted')
            if not terms_accepted:
                messages.error(request, 'Please accept the terms and conditions.')
                return redirect('checkout')
            
            try:
                with transaction.atomic():
                    # Save address
                    address = form.save(commit=False)
                    if request.user.is_authenticated:
                        address.user = request.user
                    address.method = 'COD'  # Force COD for simplicity
                    address.payment_draft = 'APPROVED'
                    address.save()
                    
                    # Create payment record for COD
                    payment = Payment.objects.create(
                        transaction_id=f"COD-{address.id}",
                        amount=cart_total,
                        paid_at=None,
                        is_paid=False
                    )
                    
                    # Create order
                    order = Order.objects.create(
                        user=request.user if request.user.is_authenticated else None,
                        payment=payment,
                        address=address,
                        total_price=cart_total,
                        status='PENDING',
                    )
                    
                    # Create order items from cart
                    for item in cart_items:
                        try:
                            product = Product.objects.get(id=item['id'])
                            OrderItem.objects.create(
                                order=order,
                                product=product,
                                quantity=item['quantity'],
                                price=product.price,
                            )
                        except Product.DoesNotExist:
                            messages.error(request, f"Product {item['name']} no longer exists.")
                            return redirect('checkout')
                    
                    # Clear cart from session
                    if request.user.is_authenticated:
                        from cart.models import CartItem
                        CartItem.objects.filter(user=request.user).delete()
                    else:
                        request.session.pop('cart', None)
                        request.session.modified = True

                    messages.success(request, f'Order placed successfully! Order Number: {order.order_number}')
                    return redirect('order_complete')
                    
            except Exception as e:
                messages.error(request, f'An error occurred: {str(e)}')
                return redirect('checkout')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = AddressForm()
        # Set default payment method to COD
        form.fields['method'].initial = 'COD'
        # Pre-fill form with user information if logged in
        if request.user.is_authenticated:
            if request.user.first_name:
                form.fields['first_name'].initial = request.user.first_name
            if request.user.last_name:
                form.fields['last_name'].initial = request.user.last_name
            if request.user.email:
                form.fields['email'].initial = request.user.email
    
    context = {
        'form': form,
        'cart_items': cart_items,
        'cart_total': cart_total,
        'button': 'Confirm Order',
    }
    return render(request, 'payment/checkout.html', context)


def order_complete(request):
    """Order completion page"""
    # Get the most recent order for the user
    order = None
    if request.user.is_authenticated:
        order = Order.objects.filter(user=request.user).order_by('-created_at').first()
    else:
        # For guest users, try to get order from session or check latest orders
        # This is a fallback - ideally orders should be linked to users
        order = Order.objects.order_by('-created_at').first()
    
    context = {
        'order': order,
    }
    return render(request, 'payment/order_complete.html', context)

def shop_cancel(request):
    return render(request, 'payment/cancel.html')

def success(request):
    checkout_services = CheckoutServices()
    success, message = checkout_services.stripe_payment_success(request)
    if success:
        messages.success(request, message)
    else:
        messages.error(request, message)
        
    return render(request, 'payment/success.html')

