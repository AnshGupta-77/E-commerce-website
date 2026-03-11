from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import Order, OrderItem
from cart.models import Cart, CartItem
from delivery.models import DeliveryLocation
from products.models import Product
import json


@login_required
def checkout(request):
    """Checkout page."""
    try:
        cart = Cart.objects.get(user=request.user)
        cart_items = cart.items.all().select_related('product')
        
        if not cart_items:
            messages.error(request, 'Your cart is empty.')
            return redirect('cart')
        
    except Cart.DoesNotExist:
        messages.error(request, 'Your cart is empty.')
        return redirect('cart')
    
    delivery_locations = DeliveryLocation.objects.filter(is_active=True)
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'delivery_locations': delivery_locations,
    }
    return render(request, 'orders/checkout.html', context)


@login_required
@transaction.atomic
def place_order(request):
    """Place order."""
    if request.method != 'POST':
        return redirect('checkout')
    
    try:
        cart = Cart.objects.get(user=request.user)
        cart_items = cart.items.all().select_related('product')
        
        if not cart_items:
            messages.error(request, 'Your cart is empty.')
            return redirect('cart')
        
    except Cart.DoesNotExist:
        messages.error(request, 'Your cart is empty.')
        return redirect('cart')
    
    # Get form data
    full_name = request.POST.get('full_name', request.user.get_full_name())
    phone = request.POST.get('phone', request.user.phone or '')
    email = request.POST.get('email', request.user.email)
    delivery_address = request.POST.get('delivery_address', request.user.address or '')
    delivery_location_id = request.POST.get('delivery_location')
    payment_method = request.POST.get('payment_method', 'cod')
    
    # Validation
    if not all([full_name, phone, email, delivery_address, delivery_location_id]):
        messages.error(request, 'Please fill in all required fields.')
        return redirect('checkout')
    
    try:
        delivery_location = DeliveryLocation.objects.get(id=delivery_location_id, is_active=True)
    except DeliveryLocation.DoesNotExist:
        messages.error(request, 'Invalid delivery location selected.')
        return redirect('checkout')
    
    # Calculate totals
    subtotal = sum(item.total_price for item in cart_items)
    delivery_charge = delivery_location.delivery_charge
    total_price = subtotal + delivery_charge
    
    # Create order
    order = Order.objects.create(
        user=request.user,
        full_name=full_name,
        phone=phone,
        email=email,
        delivery_location=delivery_location,
        delivery_address=delivery_address,
        delivery_charge=delivery_charge,
        subtotal=subtotal,
        total_price=total_price,
        payment_method=payment_method,
    )
    
    # Create order items and update stock
    for cart_item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=cart_item.product,
            quantity=cart_item.quantity,
            price=cart_item.product.price,
        )
        
        # Update stock
        product = cart_item.product
        product.stock -= cart_item.quantity
        product.save()
    
    # Clear cart
    cart.items.all().delete()
    
    # Handle payment method
    if payment_method == 'razorpay':
        return redirect('payment_razorpay', order_id=order.id)
    else:
        messages.success(request, f'Order placed successfully! Order number: {order.order_number}')
        return redirect('order_confirmation', order_id=order.id)


@login_required
def order_confirmation(request, order_id):
    """Order confirmation page."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = order.items.all().select_related('product')
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'orders/order_confirmation.html', context)


@login_required
def order_detail(request, order_id):
    """Order detail page."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = order.items.all().select_related('product')
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    return render(request, 'orders/order_detail.html', context)


@login_required
def cancel_order(request, order_id):
    """Cancel order."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.status in ['pending', 'confirmed']:
        order.status = 'cancelled'
        order.save()
        
        # Restore stock
        for item in order.items.all():
            product = item.product
            product.stock += item.quantity
            product.save()
        
        messages.success(request, 'Order cancelled successfully.')
    else:
        messages.error(request, 'This order cannot be cancelled.')
    
    return redirect('my_orders')
