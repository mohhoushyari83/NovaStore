
from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import (
    Category,
    Product,
    ProductColor,
    ProductImage,
    ProductSpecification,
    Favorite,
    Review,
    DiscountCode,
    Order,
    OrderItem,
    Notification,
    SupportTicket,
    SupportMessage,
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
        'name', 'category', 'price', 'discount_price',
        'stock', 'stock_status', 'is_active', 'created_at',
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


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('product__name', 'user__username', 'comment')
    readonly_fields = ('created_at',)


@admin.register(DiscountCode)
class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = (
        'code', 'discount_percent', 'is_active',
        'start_date', 'end_date', 'used_count', 'max_uses',
    )
    list_filter = ('is_active', 'created_at')
    search_fields = ('code',)
    list_editable = ('is_active',)
    readonly_fields = ('used_count', 'created_at')

    fieldsets = (
        ('اطلاعات کد تخفیف', {
            'fields': ('code', 'discount_percent', 'is_active')
        }),
        ('محدودیت اعتبار', {
            'fields': ('start_date', 'end_date', 'max_uses')
        }),
        ('آمار استفاده', {
            'fields': ('used_count', 'created_at')
        }),
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    fields = (
        'product_name', 'color_name', 'price',
        'quantity', 'total_price',
    )
    readonly_fields = (
        'product_name', 'color_name', 'price',
        'quantity', 'total_price',
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number', 'customer_name', 'phone',
        'total_price', 'status', 'payment_status', 'created_at',
    )
    list_filter = ('status', 'payment_status', 'created_at')
    search_fields = (
        'order_number', 'first_name', 'last_name',
        'phone', 'user__username',
    )
    readonly_fields = (
        'order_number', 'user', 'subtotal', 'discount_code',
        'discount_code_text', 'discount_percent', 'discount_amount',
        'shipping_cost', 'total_price', 'created_at', 'updated_at',
    )
    list_per_page = 25
    inlines = [OrderItemInline]

    fieldsets = (
        ('اطلاعات سفارش', {
            'fields': ('order_number', 'user', 'created_at', 'updated_at')
        }),
        ('اطلاعات گیرنده', {
            'fields': (
                'first_name', 'last_name', 'phone',
                'postal_code', 'address', 'description',
            )
        }),
        ('اطلاعات مالی', {
            'fields': (
                'subtotal', 'discount_code', 'discount_code_text',
                'discount_percent', 'discount_amount',
                'shipping_cost', 'total_price',
            )
        }),
        ('وضعیت سفارش', {
            'fields': ('status', 'payment_status')
        }),
    )

    @admin.display(description='نام گیرنده')
    def customer_name(self, obj):
        return f'{obj.first_name} {obj.last_name}'

    def save_model(self, request, obj, form, change):
        old_status = None
        old_payment_status = None

        if change:
            old_order = Order.objects.filter(pk=obj.pk).first()
            if old_order:
                old_status = old_order.status
                old_payment_status = old_order.payment_status

        super().save_model(request, obj, form, change)

        if not change:
            return

        order_link = reverse(
            'order_success',
            kwargs={'order_number': obj.order_number}
        )

        if old_status != obj.status:
            Notification.objects.create(
                user=obj.user,
                title='تغییر وضعیت سفارش',
                message=(
                    f'وضعیت سفارش شماره {obj.order_number} '
                    f'به «{obj.get_status_display()}» تغییر کرد.'
                ),
                notification_type='order',
                link=order_link,
            )

        if old_payment_status != obj.payment_status:
            Notification.objects.create(
                user=obj.user,
                title='تغییر وضعیت پرداخت',
                message=(
                    f'وضعیت پرداخت سفارش شماره {obj.order_number} '
                    f'به «{obj.get_payment_status_display()}» تغییر کرد.'
                ),
                notification_type='payment',
                link=order_link,
            )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'user', 'notification_type',
        'read_status', 'is_read', 'created_at',
    )
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('title', 'message', 'user__username')
    list_editable = ('is_read',)
    readonly_fields = ('created_at',)
    list_per_page = 30

    fieldsets = (
        ('اطلاعات اعلان', {
            'fields': (
                'user', 'title', 'message',
                'notification_type', 'link',
            )
        }),
        ('وضعیت اعلان', {
            'fields': ('is_read', 'created_at')
        }),
    )

    @admin.display(description='وضعیت خواندن')
    def read_status(self, obj):
        if obj.is_read:
            return format_html(
                '<span style="color:green;">خوانده شده</span>'
            )
        return format_html(
            '<span style="color:#e6a23c;">خوانده نشده</span>'
        )


class SupportMessageInline(admin.TabularInline):
    model = SupportMessage
    extra = 1
    fields = ('message', 'sender', 'is_admin_reply', 'created_at')
    readonly_fields = ('sender', 'is_admin_reply', 'created_at')
    ordering = ('created_at',)


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = (
        'ticket_number',
        'subject',
        'user',
        'category',
        'status',
        'created_at',
        'updated_at',
    )

    list_filter = ('status', 'category', 'created_at')
    search_fields = (
        'ticket_number',
        'subject',
        'user__username',
    )

    readonly_fields = (
        'ticket_number',
        'user',
        'created_at',
        'updated_at',
    )

    inlines = [SupportMessageInline]
    list_per_page = 25

    fieldsets = (
        ('اطلاعات درخواست', {
            'fields': (
                'ticket_number',
                'user',
                'subject',
                'category',
                'status',
            )
        }),
        ('تاریخ‌ها', {
            'fields': ('created_at', 'updated_at')
        }),
    )

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        new_messages = []

        for obj in instances:
            if isinstance(obj, SupportMessage) and obj._state.adding:
                obj.sender = request.user
                obj.is_admin_reply = True
                new_messages.append(obj)

            obj.save()

        for obj in formset.deleted_objects:
            obj.delete()

        formset.save_m2m()

        if new_messages:
            ticket = form.instance

            ticket.status = 'answered'
            ticket.save(update_fields=['status', 'updated_at'])

            for message in new_messages:
                Notification.objects.create(
                    user=ticket.user,
                    title='پاسخ جدید پشتیبانی',
                    message=(
                        f'پشتیبانی به درخواست شماره '
                        f'{ticket.ticket_number} پاسخ داد.'
                    ),
                    notification_type='general',
                    link=reverse(
                        'support_ticket_detail',
                        kwargs={'ticket_id': ticket.pk}
                    ),
                )
