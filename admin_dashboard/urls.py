"""Admin Dashboard URLs"""
from django.urls import path
from . import views
from . import analytics_views

urlpatterns = [
    # Legacy dashboard views (fallback)
    path('legacy/', views.admin_dashboard, name='admin_dashboard'),
    path('legacy/orders/', views.admin_orders, name='admin_orders'),
    path('legacy/orders/update/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('legacy/products/', views.admin_products, name='admin_products'),
    path('legacy/products/toggle/<int:product_id>/', views.toggle_product_status, name='toggle_product_status'),
    path('legacy/users/', views.admin_users, name='admin_users'),
    path('legacy/settings/', views.admin_site_settings, name='admin_site_settings'),
    
    # New Analytics Dashboard URLs
    path('', analytics_views.admin_analytics_dashboard, name='admin_analytics_dashboard'),
    path('orders/', analytics_views.admin_orders_analytics, name='admin_orders_analytics'),
    path('revenue/', analytics_views.admin_revenue_analytics, name='admin_revenue_analytics'),
    path('products/', analytics_views.admin_products_analytics, name='admin_products_analytics'),
    path('products/add/', analytics_views.admin_add_product, name='admin_add_product'),
    path('customers/', analytics_views.admin_customers_analytics, name='admin_customers_analytics'),
]
