
from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'price',
        'discount_price',
        'is_active',
        'created_at',
    )

    list_filter = ('is_active', 'created_at')

    search_fields = ('name', 'description')

    list_editable = ('price', 'discount_price', 'is_active')

    ordering = ('-created_at',)
