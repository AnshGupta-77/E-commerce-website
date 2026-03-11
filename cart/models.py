from django.db import models
from django.conf import settings
from products.models import Product


class Cart(models.Model):
    """Shopping cart model."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        if self.user:
            return f"Cart - {self.user.username}"
        return f"Cart - {self.session_id}"
    
    @property
    def total_price(self):
        """Calculate total price of all items in cart."""
        total = sum(item.total_price for item in self.items.all())
        return total
    
    @property
    def total_items(self):
        """Count total items in cart."""
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    """Cart item model."""
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['cart', 'product']
    
    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
    
    @property
    def total_price(self):
        """Calculate total price for this item."""
        return self.product.price * self.quantity
    
    def get_unit_display(self):
        """Return quantity with unit type."""
        unit = self.product.get_unit_type_display()
        return f"{self.quantity} {unit}"
