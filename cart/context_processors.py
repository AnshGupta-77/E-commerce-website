from .models import Cart


def cart_context(request):
    """Add cart data to template context."""
    cart_count = 0
    cart_total = 0
    
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user)
            cart_count = cart.total_items
            cart_total = cart.total_price
        except Cart.DoesNotExist:
            pass
    else:
        session_id = request.session.session_key
        if session_id:
            try:
                cart = Cart.objects.get(session_id=session_id, user=None)
                cart_count = cart.total_items
                cart_total = cart.total_price
            except Cart.DoesNotExist:
                pass
    
    return {
        'cart_count': cart_count,
        'cart_total': cart_total,
    }
