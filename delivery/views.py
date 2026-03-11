from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import DeliveryLocation


def get_delivery_charge(request, location_id):
    """AJAX endpoint to get delivery charge for a location."""
    try:
        location = get_object_or_404(DeliveryLocation, id=location_id, is_active=True)
        return JsonResponse({
            'success': True,
            'delivery_charge': float(location.delivery_charge),
            'location_name': location.display_name,
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e),
        })
