from django.urls import path
from . import views

urlpatterns = [
    path('razorpay/<int:order_id>/', views.payment_razorpay, name='payment_razorpay'),
    path('verify/', views.payment_verify, name='payment_verify'),
    path('success/<int:order_id>/', views.payment_success, name='payment_success'),
    path('failed/<int:order_id>/', views.payment_failed, name='payment_failed'),
]
