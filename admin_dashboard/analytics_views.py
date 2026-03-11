"""
Complete Custom Admin Dashboard Analytics System for Ansh Traders
"""
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count, Avg, F, Q
from django.db.models.functions import TruncDate, TruncMonth, TruncYear
from django.utils import timezone
from datetime import timedelta, datetime
import json

from orders.models import Order, OrderItem
from products.models import Product, Category
from users.models import User
from cart.models import Cart, CartItem


# ==================== MAIN DASHBOARD ====================

@staff_member_required
def admin_analytics_dashboard(request):
    """Main admin dashboard with 4 analytics cards."""
    
    # Basic counts
    total_orders = Order.objects.count()
    total_products = Product.objects.filter(is_active=True).count()
    total_customers = User.objects.filter(is_staff=False, is_superuser=False).count()
    total_revenue = Order.objects.filter(payment_status='paid').aggregate(
        total=Sum('total_price')
    )['total'] or 0
    
    # Recent activity (last 7 days)
    week_ago = timezone.now() - timedelta(days=7)
    recent_orders = Order.objects.filter(created_at__gte=week_ago).count()
    recent_revenue = Order.objects.filter(
        created_at__gte=week_ago,
        payment_status='paid'
    ).aggregate(total=Sum('total_price'))['total'] or 0
    
    # Order status distribution
    order_status_data = Order.objects.values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    # Recent orders list
    latest_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    # Low stock alerts
    low_stock_products = Product.objects.filter(stock__lte=10, is_active=True)[:5]
    
    context = {
        'total_orders': total_orders,
        'total_products': total_products,
        'total_customers': total_customers,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'recent_revenue': recent_revenue,
        'order_status_data': order_status_data,
        'latest_orders': latest_orders,
        'low_stock_products': low_stock_products,
    }
    return render(request, 'admin/dashboard.html', context)


# ==================== ORDERS ANALYTICS ====================

@staff_member_required
def admin_orders_analytics(request):
    """Comprehensive orders analytics page."""
    
    # All orders table
    orders = Order.objects.select_related('user').order_by('-created_at')
    
    # Order status distribution for pie chart
    status_distribution = Order.objects.values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    status_labels = [item['status'] for item in status_distribution]
    status_data = [item['count'] for item in status_distribution]
    
    # Orders per day (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    orders_per_day = Order.objects.filter(
        created_at__gte=thirty_days_ago
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        count=Count('id')
    ).order_by('date')
    
    day_labels = [item['date'].strftime('%d %b') for item in orders_per_day]
    day_data = [item['count'] for item in orders_per_day]
    
    # Orders per month (last 12 months)
    twelve_months_ago = timezone.now() - timedelta(days=365)
    orders_per_month = Order.objects.filter(
        created_at__gte=twelve_months_ago
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    month_labels = [item['month'].strftime('%b %Y') for item in orders_per_month]
    month_data = [item['count'] for item in orders_per_month]
    
    # Orders by city/location
    orders_by_city = Order.objects.values('delivery_location__city').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    city_labels = [item['delivery_location__city'] or 'Unknown' for item in orders_by_city]
    city_data = [item['count'] for item in orders_by_city]
    
    # Top customers by orders
    top_customers = User.objects.filter(
        is_staff=False
    ).annotate(
        order_count=Count('order')
    ).order_by('-order_count')[:10]
    
    context = {
        'orders': orders,
        'status_labels': json.dumps(status_labels),
        'status_data': json.dumps(status_data),
        'day_labels': json.dumps(day_labels),
        'day_data': json.dumps(day_data),
        'month_labels': json.dumps(month_labels),
        'month_data': json.dumps(month_data),
        'city_labels': json.dumps(city_labels),
        'city_data': json.dumps(city_data),
        'top_customers': top_customers,
    }
    return render(request, 'admin/orders.html', context)


# ==================== REVENUE ANALYTICS ====================

@staff_member_required
def admin_revenue_analytics(request):
    """Revenue analytics page with charts."""
    
    # Total revenue
    total_revenue = Order.objects.filter(payment_status='paid').aggregate(
        total=Sum('total_price')
    )['total'] or 0
    
    # Last 7 days revenue
    seven_days_ago = timezone.now() - timedelta(days=7)
    revenue_last_7_days = Order.objects.filter(
        created_at__gte=seven_days_ago,
        payment_status='paid'
    ).aggregate(total=Sum('total_price'))['total'] or 0
    
    # Last 30 days revenue
    thirty_days_ago = timezone.now() - timedelta(days=30)
    revenue_last_30_days = Order.objects.filter(
        created_at__gte=thirty_days_ago,
        payment_status='paid'
    ).aggregate(total=Sum('total_price'))['total'] or 0
    
    # Revenue per day (last 7 days)
    daily_revenue = Order.objects.filter(
        created_at__gte=seven_days_ago,
        payment_status='paid'
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        revenue=Sum('total_price')
    ).order_by('date')
    
    daily_labels = [item['date'].strftime('%a') for item in daily_revenue]
    daily_data = [float(item['revenue'] or 0) for item in daily_revenue]
    
    # Revenue per month (last 12 months)
    twelve_months_ago = timezone.now() - timedelta(days=365)
    monthly_revenue = Order.objects.filter(
        created_at__gte=twelve_months_ago,
        payment_status='paid'
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        revenue=Sum('total_price')
    ).order_by('month')
    
    monthly_labels = [item['month'].strftime('%b %Y') for item in monthly_revenue]
    monthly_data = [float(item['revenue'] or 0) for item in monthly_revenue]
    
    # Revenue per year
    yearly_revenue = Order.objects.filter(
        payment_status='paid'
    ).annotate(
        year=TruncYear('created_at')
    ).values('year').annotate(
        revenue=Sum('total_price')
    ).order_by('year')
    
    yearly_labels = [str(item['year'].year) for item in yearly_revenue]
    yearly_data = [float(item['revenue'] or 0) for item in yearly_revenue]
    
    context = {
        'total_revenue': total_revenue,
        'revenue_last_7_days': revenue_last_7_days,
        'revenue_last_30_days': revenue_last_30_days,
        'daily_labels': json.dumps(daily_labels),
        'daily_data': json.dumps(daily_data),
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_data': json.dumps(monthly_data),
        'yearly_labels': json.dumps(yearly_labels),
        'yearly_data': json.dumps(yearly_data),
    }
    return render(request, 'admin/revenue.html', context)


# ==================== PRODUCTS ANALYTICS ====================

@staff_member_required
def admin_products_analytics(request):
    """Products management and analytics page."""
    
    # All products
    products = Product.objects.select_related('category').order_by('-created_at')
    
    # Low stock products
    low_stock_products = Product.objects.filter(stock__lte=10, is_active=True)
    
    # Most ordered products
    most_ordered = OrderItem.objects.values(
        'product__name', 'product__id'
    ).annotate(
        total_ordered=Sum('quantity')
    ).order_by('-total_ordered')[:10]
    
    most_ordered_labels = [item['product__name'] for item in most_ordered]
    most_ordered_data = [item['total_ordered'] for item in most_ordered]
    
    # Products by category
    products_by_category = Product.objects.values('category__name').annotate(
        count=Count('id')
    ).order_by('-count')
    
    category_labels = [item['category__name'] for item in products_by_category]
    category_data = [item['count'] for item in products_by_category]
    
    # Stock status distribution
    stock_status = [
        {'label': 'In Stock', 'count': Product.objects.filter(stock__gt=10, is_active=True).count()},
        {'label': 'Low Stock', 'count': Product.objects.filter(stock__gt=0, stock__lte=10, is_active=True).count()},
        {'label': 'Out of Stock', 'count': Product.objects.filter(stock=0, is_active=True).count()},
    ]
    
    context = {
        'products': products,
        'low_stock_products': low_stock_products,
        'most_ordered_labels': json.dumps(most_ordered_labels),
        'most_ordered_data': json.dumps(most_ordered_data),
        'category_labels': json.dumps(category_labels),
        'category_data': json.dumps(category_data),
        'stock_status': stock_status,
    }
    return render(request, 'admin/products.html', context)


@staff_member_required
def admin_add_product(request):
    """Custom add product form."""
    
    categories = Category.objects.filter(is_active=True)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        category_id = request.POST.get('category')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        unit_type = request.POST.get('unit_type')
        is_active = request.POST.get('is_active') == 'on'
        is_featured = request.POST.get('is_featured') == 'on'
        min_quantity = request.POST.get('min_quantity', 1)
        
        # Create product
        product = Product.objects.create(
            name=name,
            description=description,
            category_id=category_id,
            price=price,
            stock=stock,
            unit_type=unit_type,
            is_active=is_active,
            is_featured=is_featured,
            min_quantity=min_quantity
        )
        
        # Handle image upload
        if request.FILES.get('image'):
            product.image = request.FILES['image']
            product.save()
        
        # Handle video upload
        if request.FILES.get('video'):
            product.video = request.FILES['video']
            product.save()
        
        messages.success(request, f'Product "{name}" created successfully!')
        return redirect('admin_products_analytics')
    
    context = {
        'categories': categories,
        'unit_choices': Product.UNIT_CHOICES,
    }
    return render(request, 'admin/add_product.html', context)


# ==================== CUSTOMERS ANALYTICS ====================

@staff_member_required
def admin_customers_analytics(request):
    """Customers analytics page."""
    
    # All customers
    customers = User.objects.filter(is_staff=False, is_superuser=False).order_by('-date_joined')
    
    # Total customers
    total_customers = customers.count()
    
    # New customers per month (last 12 months)
    twelve_months_ago = timezone.now() - timedelta(days=365)
    customers_per_month = User.objects.filter(
        is_staff=False,
        is_superuser=False,
        date_joined__gte=twelve_months_ago
    ).annotate(
        month=TruncMonth('date_joined')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    month_labels = [item['month'].strftime('%b %Y') for item in customers_per_month]
    month_data = [item['count'] for item in customers_per_month]
    
    # Top customers by revenue
    top_customers_revenue = User.objects.filter(
        is_staff=False
    ).annotate(
        total_spent=Sum('order__total_price', filter=Q(order__payment_status='paid'))
    ).order_by('-total_spent')[:10]
    
    # Customers last 7 days
    seven_days_ago = timezone.now() - timedelta(days=7)
    new_customers_7_days = User.objects.filter(
        is_staff=False,
        date_joined__gte=seven_days_ago
    ).count()
    
    # Customer lifetime value (average)
    avg_customer_value = Order.objects.filter(
        payment_status='paid'
    ).aggregate(avg=Avg('total_price'))['avg'] or 0
    
    context = {
        'customers': customers,
        'total_customers': total_customers,
        'month_labels': json.dumps(month_labels),
        'month_data': json.dumps(month_data),
        'top_customers': top_customers_revenue,
        'new_customers_7_days': new_customers_7_days,
        'avg_customer_value': avg_customer_value,
    }
    return render(request, 'admin/customers.html', context)
