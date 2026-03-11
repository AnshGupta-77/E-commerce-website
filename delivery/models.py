from django.db import models


class DeliveryLocation(models.Model):
    """Delivery location with charges."""
    
    city = models.CharField(max_length=100)
    area = models.CharField(max_length=200)
    delivery_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['city', 'area']
        ordering = ['city', 'area']
    
    def __str__(self):
        return f"{self.city} - {self.area} (₹{self.delivery_charge})"
    
    @property
    def display_name(self):
        return f"{self.city}, {self.area}"
