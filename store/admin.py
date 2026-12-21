
from django.contrib import admin
from .models import (
    Category,
    Product,
    ProductColor,
    ProductImage,
    ProductSpecification,
    Favorite,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)


class ProductColorInline(admin.TabularInline):
    model = ProductColor
    extra = 1
    fields = ('name', 'hex_code')


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3
    fields = ('image', 'alt_text')


class ProductSpecificationInline(admin.TabularInline):
    model = ProductSpecification
    extra = 4
    fields = ('name', 'value')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'category',
        'price',
        'discount_price',
        'stock',
        'stock_status',
        'is_active',
        'created_at',
    )
    list_filter = ('is_active', 'category')
    search_fields = ('name', 'description')
    list_editable = ('stock', 'is_active')
    inlines = [
        ProductColorInline,
        ProductImageInline,
        ProductSpecificationInline,
    ]

    @admin.display(description='وضعیت موجودی')
    def stock_status(self, obj):
        if obj.stock > 0:
            return f'موجود ({obj.stock} عدد)'
        return 'ناموجود'


@admin.register(ProductColor)
class ProductColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'product', 'hex_code')
    list_filter = ('product',)
    search_fields = ('name', 'product__name')


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('product', 'alt_text', 'created_at')
    list_filter = ('product',)
    search_fields = ('product__name', 'alt_text')


@admin.register(ProductSpecification)
class ProductSpecificationAdmin(admin.ModelAdmin):
    list_display = ('product', 'name', 'value')
    list_filter = ('product',)
    search_fields = ('product__name', 'name', 'value')


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'product__name')
    readonly_fields = ('created_at',)
