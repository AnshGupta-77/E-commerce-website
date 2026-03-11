# Payments app models - using Order model for payment details
# Additional payment models can be added here if needed

# from django.db import models
# from django.conf import settings

# class PaymentTransaction(models.Model):
#     """Payment transaction record."""
#     user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
#     order = models.ForeignKey('orders.Order', on_delete=models.CASCADE)
#     amount = models.DecimalField(max_digits=12, decimal_places=2)
#     payment_method = models.CharField(max_length=50)
#     transaction_id = models.CharField(max_length=100, blank=True, null=True)
#     status = models.CharField(max_length=20, default='pending')
#     created_at = models.DateTimeField(auto_now_add=True)
