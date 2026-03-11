"""Admin Dashboard Views"""
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta

from orders.models import Order, OrderItem
from products.models import Product, Category, SiteSettings
from users.models import User
from cart.models import Cart


@staff_member_required
def admin_dashboard(request):
    """Admin dashboard main page."""
    # Statistics
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    total_users = User.objects.filter(is_staff=False).count()
    total_revenue = Order.objects.filter(payment_status='paid').aggregate(
        total=Sum('total_price')
    )['total'] or 0
    
    # Recent orders
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    # Low stock products
    low_stock_products = Product.objects.filter(stock__lte=10, is_active=True)[:10]
    
    # Orders by status
    pending_orders = Order.objects.filter(status='pending').count()
    confirmed_orders = Order.objects.filter(status='confirmed').count()
    shipped_orders = Order.objects.filter(status='shipped').count()
    delivered_orders = Order.objects.filter(status='delivered').count()
    
    # This week's orders
    week_ago = timezone.now() - timedelta(days=7)
    weekly_orders = Order.objects.filter(created_at__gte=week_ago).count()
    weekly_revenue = Order.objects.filter(
        created_at__gte=week_ago,
        payment_status='paid'
    ).aggregate(total=Sum('total_price'))['total'] or 0
    
    context = {
        'total_orders': total_orders,
        'total_products': total_products,
        'total_users': total_users,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
        'pending_orders': pending_orders,
        'confirmed_orders': confirmed_orders,
        'shipped_orders': shipped_orders,
        'delivered_orders': delivered_orders,
        'weekly_orders': weekly_orders,
        'weekly_revenue': weekly_revenue,
    }
    return render(request, 'admin_dashboard/dashboard.html', context)


@staff_member_required
def admin_orders(request):
    """Admin orders management."""
    orders = Order.objects.select_related('user').order_by('-created_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    
    context = {
        'orders': orders,
        'status_filter': status,
    }
    return render(request, 'admin_dashboard/orders.html', context)


@staff_member_required
def update_order_status(request, order_id):
    """Update order status."""
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']:
            order.status = new_status
            order.save()
            messages.success(request, f'Order #{order.order_number} status updated to {order.get_status_display()}')
        else:
            messages.error(request, 'Invalid status')
    
    return redirect('admin_orders')


@staff_member_required
def admin_products(request):
    """Admin products management."""
    products = Product.objects.select_related('category').order_by('-created_at')
    categories = Category.objects.all()
    
    # Filter by category
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Filter by status
    status = request.GET.get('status')
    if status == 'active':
        products = products.filter(is_active=True)
    elif status == 'inactive':
        products = products.filter(is_active=False)
    
    context = {
        'products': products,
        'categories': categories,
    }
    return render(request, 'admin_dashboard/products.html', context)


@staff_member_required
def toggle_product_status(request, product_id):
    """Toggle product active status."""
    product = get_object_or_404(Product, id=product_id)
    product.is_active = not product.is_active
    product.save()
    status = 'activated' if product.is_active else 'deactivated'
    messages.success(request, f'Product "{product.name}" {status}')
    return redirect('admin_products')


@staff_member_required
def admin_users(request):
    """Admin users management."""
    users = User.objects.filter(is_staff=False).order_by('-date_joined')
    context = {
        'users': users,
    }
    return render(request, 'admin_dashboard/users.html', context)


@staff_member_required
def admin_site_settings(request):
    """Manage site settings (banner, background images)."""
    from products.models import SiteSettings
    settings = SiteSettings.get_active()
    
    if request.method == 'POST':
        settings.banner_title = request.POST.get('banner_title', settings.banner_title)
        settings.banner_subtitle = request.POST.get('banner_subtitle', settings.banner_subtitle)
        settings.show_video = request.POST.get('show_video') == 'on'
        settings.is_active = request.POST.get('is_active') == 'on'
        
        if request.FILES.get('banner_image'):
            settings.banner_image = request.FILES['banner_image']
        if request.FILES.get('banner_video'):
            settings.banner_video = request.FILES['banner_video']
        if request.FILES.get('background_image'):
            settings.background_image = request.FILES['background_image']
        
        settings.save()
        messages.success(request, 'Site settings updated successfully!')
        return redirect('admin_site_settings')
    
    context = {
        'settings': settings,
    }
    return render(request, 'admin_dashboard/site_settings.html', context)
