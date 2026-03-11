from django.urls import path
from . import views

urlpatterns = [
    path('charge/<int:location_id>/', views.get_delivery_charge, name='get_delivery_charge'),
]
