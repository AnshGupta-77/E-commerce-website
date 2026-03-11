from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import razorpay
from orders.models import Order


@login_required
def payment_razorpay(request, order_id):
    """Razorpay payment page."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    
    if order.payment_status == 'paid':
        messages.info(request, 'This order has already been paid.')
        return redirect('order_confirmation', order_id=order.id)
    
    # Initialize Razorpay client
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    
    # Create Razorpay order
    razorpay_order = client.order.create({
        'amount': int(order.total_price * 100),  # Amount in paise
        'currency': 'INR',
        'payment_capture': '1',
    })
    
    # Save Razorpay order ID
    order.razorpay_order_id = razorpay_order['id']
    order.save()
    
    context = {
        'order': order,
        'razorpay_order_id': razorpay_order['id'],
        'razorpay_key_id': settings.RAZORPAY_KEY_ID,
        'amount': int(order.total_price * 100),
        'currency': 'INR',
    }
    return render(request, 'payments/razorpay_payment.html', context)


@csrf_exempt
@login_required
def payment_verify(request):
    """Verify Razorpay payment."""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid request method'})
    
    try:
        import json
        data = json.loads(request.body)
        
        razorpay_payment_id = data.get('razorpay_payment_id')
        razorpay_order_id = data.get('razorpay_order_id')
        razorpay_signature = data.get('razorpay_signature')
        order_id = data.get('order_id')
        
        # Get the order
        order = get_object_or_404(Order, id=order_id, user=request.user)
        
        # Verify payment signature
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        
        params_dict = {
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        }
        
        try:
            client.utility.verify_payment_signature(params_dict)
            
            # Payment successful
            order.payment_status = 'paid'
            order.razorpay_payment_id = razorpay_payment_id
            order.razorpay_signature = razorpay_signature
            order.save()
            
            return JsonResponse({
                'success': True,
                'redirect_url': f'/orders/confirmation/{order.id}/'
            })
            
        except razorpay.errors.SignatureVerificationError:
            order.payment_status = 'failed'
            order.save()
            return JsonResponse({
                'success': False,
                'error': 'Payment verification failed'
            })
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })


@login_required
def payment_success(request, order_id):
    """Payment success page."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    messages.success(request, f'Payment successful! Order number: {order.order_number}')
    return redirect('order_confirmation', order_id=order.id)


@login_required
def payment_failed(request, order_id):
    """Payment failed page."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order.payment_status = 'failed'
    order.save()
    messages.error(request, 'Payment failed. Please try again or choose a different payment method.')
    return redirect('payment_razorpay', order_id=order.id)
