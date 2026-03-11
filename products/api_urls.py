"""API URLs for products app."""
from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework.decorators import api_view
from rest_framework.response import Response
from products.models import Category, Product
from cart.models import Cart, CartItem
from orders.models import Order


@api_view(['GET'])
def api_products(request):
    """API endpoint for products."""
    products = Product.objects.filter(is_active=True)
    data = []
    for product in products:
        data.append({
            'id': product.id,
            'name': product.name,
            'slug': product.slug,
            'description': product.description,
            'price': float(product.price),
            'unit_type': product.unit_type,
            'unit_display': product.get_unit_type_display(),
            'min_quantity': float(product.min_quantity),
            'stock': float(product.stock),
            'category': {
                'id': product.category.id,
                'name': product.category.name,
                'slug': product.category.slug,
            },
            'image': request.build_absolute_uri(product.image.url) if product.image else None,
            'is_in_stock': product.is_in_stock,
        })
    return Response(data)


@api_view(['GET'])
def api_categories(request):
    """API endpoint for categories."""
    categories = Category.objects.filter(is_active=True)
    data = []
    for category in categories:
        data.append({
            'id': category.id,
            'name': category.name,
            'slug': category.slug,
            'description': category.description,
        })
    return Response(data)


@api_view(['GET'])
def api_cart(request):
    """API endpoint for cart."""
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required'}, status=401)
    
    try:
        cart = Cart.objects.get(user=request.user)
        items = []
        for item in cart.items.all():
            items.append({
                'id': item.id,
                'product': {
                    'id': item.product.id,
                    'name': item.product.name,
                    'slug': item.product.slug,
                    'price': float(item.product.price),
                    'unit_type': item.product.get_unit_type_display(),
                },
                'quantity': float(item.quantity),
                'total_price': float(item.total_price),
            })
        
        return Response({
            'id': cart.id,
            'items': items,
            'total_items': cart.total_items,
            'total_price': float(cart.total_price),
        })
    except Cart.DoesNotExist:
        return Response({
            'items': [],
            'total_items': 0,
            'total_price': 0,
        })


@api_view(['GET'])
def api_orders(request):
    """API endpoint for user orders."""
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required'}, status=401)
    
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    data = []
    for order in orders:
        items = []
        for item in order.items.all():
            items.append({
                'product_name': item.product.name,
                'quantity': float(item.quantity),
                'price': float(item.price),
            })
        
        data.append({
            'id': order.id,
            'order_number': order.order_number,
            'status': order.status,
            'payment_status': order.payment_status,
            'payment_method': order.payment_method,
            'total_price': float(order.total_price),
            'items': items,
            'created_at': order.created_at.isoformat(),
        })
    
    return Response(data)


urlpatterns = [
    path('products/', api_products, name='api_products'),
    path('categories/', api_categories, name='api_categories'),
    path('cart/', api_cart, name='api_cart'),
    path('orders/', api_orders, name='api_orders'),
]
