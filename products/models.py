from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.core.validators import FileExtensionValidator


class Category(models.Model):
    """Category model for construction materials."""
    
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('category_products', kwargs={'slug': self.slug})


class Product(models.Model):
    """Product model for construction materials."""
    
    UNIT_CHOICES = [
        ('kg', 'Kilogram (kg)'),
        ('bag', 'Bag'),
        ('trolley', 'Trolley'),
    ]
    
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    unit_type = models.CharField(max_length=10, choices=UNIT_CHOICES, default='kg')
    min_quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1, 
                                       help_text='Minimum order quantity')
    stock = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    video = models.FileField(upload_to='products/videos/', blank=True, null=True, 
                             help_text='Upload product video (optional)')
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.name} ({self.get_unit_type_display()})"
    
    def get_absolute_url(self):
        return reverse('product_detail', kwargs={'slug': self.slug})
    
    @property
    def is_in_stock(self):
        return self.stock > 0
    
    def get_display_price(self):
        """Return price per unit with unit type."""
        return f"₹{self.price}/{self.get_unit_type_display()}"


class SiteSettings(models.Model):
    """Site settings for homepage banner and background images."""
    
    banner_title = models.CharField(max_length=200, default='Premium Construction Materials')
    banner_subtitle = models.CharField(max_length=300, blank=True, 
                                       default='High-quality cement, steel, sand, and gravel at competitive prices.')
    banner_image = models.ImageField(upload_to='banners/', blank=True, null=True,
                                     help_text='Main homepage banner image (recommended: 1920x800)')
    banner_video = models.FileField(upload_to='banners/videos/', blank=True, null=True,
                                    validators=[FileExtensionValidator(allowed_extensions=['mp4', 'webm', 'ogg'])],
                                    help_text='Homepage banner video (optional, formats: mp4, webm, ogg)')
    background_image = models.ImageField(upload_to='backgrounds/', blank=True, null=True,
                                         help_text='Background image for sections')
    show_video = models.BooleanField(default=False, help_text='Show video instead of image on banner')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Site Setting'
        verbose_name_plural = 'Site Settings'
    
    def __str__(self):
        return f"Site Settings - {self.banner_title}"
    
    @classmethod
    def get_active(cls):
        """Get active site settings or create default."""
        settings = cls.objects.filter(is_active=True).first()
        if not settings:
            settings = cls.objects.create()
        return settings
