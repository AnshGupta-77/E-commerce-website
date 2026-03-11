from django.contrib import admin
from .models import Category, Product, SiteSettings


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'created_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'unit_type', 'stock', 'is_active', 'is_featured']
    list_filter = ['category', 'unit_type', 'is_active', 'is_featured']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['price', 'stock', 'is_active', 'is_featured']
    fieldsets = (
        ('Basic Information', {
            'fields': ('category', 'name', 'slug', 'description')
        }),
        ('Pricing & Stock', {
            'fields': ('price', 'unit_type', 'min_quantity', 'stock')
        }),
        ('Media', {
            'fields': ('image', 'video'),
            'description': 'Upload product images and optional video'
        }),
        ('Status', {
            'fields': ('is_active', 'is_featured')
        }),
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ['banner_title', 'is_active', 'updated_at']
    fieldsets = (
        ('Banner Text', {
            'fields': ('banner_title', 'banner_subtitle')
        }),
        ('Banner Media', {
            'fields': ('banner_image', 'banner_video', 'show_video'),
            'description': 'Upload banner image or video. Enable "Show video" to display video instead of image.'
        }),
        ('Background', {
            'fields': ('background_image',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
