from django.contrib import admin
from .models import DeliveryLocation


@admin.register(DeliveryLocation)
class DeliveryLocationAdmin(admin.ModelAdmin):
    list_display = ['city', 'area', 'delivery_charge', 'is_active']
    list_filter = ['city', 'is_active']
    search_fields = ['city', 'area']
    list_editable = ['delivery_charge', 'is_active']
