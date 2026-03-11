from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Cart, CartItem
from products.models import Product


def get_or_create_cart(request):
    """Get existing cart or create new one."""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_id = request.session.session_key
        if not session_id:
            request.session.create()
            session_id = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_id=session_id, user=None)
    return cart


def cart_view(request):
    """Display cart contents."""
    cart = get_or_create_cart(request)
    cart_items = cart.items.all().select_related('product')
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    return render(request, 'cart/cart.html', context)


def add_to_cart(request, product_id):
    """Add product to cart."""
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart = get_or_create_cart(request)
    
    # Get quantity from request
    quantity = request.POST.get('quantity', 1)
    try:
        quantity = float(quantity)
    except (ValueError, TypeError):
        quantity = 1
    
    # Check minimum quantity
    if quantity < product.min_quantity:
        messages.error(request, f'Minimum order quantity for {product.name} is {product.min_quantity} {product.get_unit_type_display()}')
        return redirect('product_detail', slug=product.slug)
    
    # Check stock availability
    if quantity > product.stock:
        messages.error(request, f'Only {product.stock} {product.get_unit_type_display()} available in stock.')
        return redirect('product_detail', slug=product.slug)
    
    # Add or update cart item
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    
    messages.success(request, f'{product.name} added to cart successfully!')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': cart.total_items,
            'message': f'{product.name} added to cart!'
        })
    
    return redirect('cart')


def update_cart(request, item_id):
    """Update cart item quantity."""
    cart_item = get_object_or_404(CartItem, id=item_id)
    
    if request.method == 'POST':
        quantity = request.POST.get('quantity', 1)
        try:
            quantity = float(quantity)
        except (ValueError, TypeError):
            quantity = 1
        
        product = cart_item.product
        
        # Check minimum quantity
        if quantity < product.min_quantity:
            messages.error(request, f'Minimum order quantity is {product.min_quantity} {product.get_unit_type_display()}')
            return redirect('cart')
        
        # Check stock
        if quantity > product.stock:
            messages.error(request, f'Only {product.stock} {product.get_unit_type_display()} available in stock.')
            return redirect('cart')
        
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
            messages.success(request, 'Cart updated successfully!')
        else:
            cart_item.delete()
            messages.success(request, 'Item removed from cart.')
    
    return redirect('cart')


def remove_from_cart(request, item_id):
    """Remove item from cart."""
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


def clear_cart(request):
    """Clear all items from cart."""
    cart = get_or_create_cart(request)
    cart.items.all().delete()
    messages.success(request, 'Cart cleared successfully!')
    return redirect('cart')
