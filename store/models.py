import uuid

from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='نام دسته‌بندی'
    )
    slug = models.SlugField(
        max_length=120,
        unique=True,
        allow_unicode=True,
        verbose_name='آدرس دسته‌بندی'
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='products',
        verbose_name='دسته‌بندی'
    )
    name = models.CharField(max_length=200, verbose_name='نام محصول')
    description = models.TextField(verbose_name='توضیحات محصول')
    price = models.PositiveIntegerField(verbose_name='قیمت اصلی')
    discount_price = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='قیمت با تخفیف'
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name='تعداد موجودی انبار'
    )
    image = models.ImageField(
        upload_to='products/',
        verbose_name='تصویر اصلی محصول'
    )
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت'
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'محصول'
        verbose_name_plural = 'محصولات'
        ordering = ['-created_at']


class ProductColor(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='colors',
        verbose_name='محصول'
    )
    name = models.CharField(max_length=50, verbose_name='نام رنگ')
    hex_code = models.CharField(
        max_length=7,
        default='#000000',
        verbose_name='کد رنگ'
    )

    def __str__(self):
        return f'{self.product.name} - {self.name}'

    class Meta:
        verbose_name = 'رنگ محصول'
        verbose_name_plural = 'رنگ‌های محصولات'
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'name'],
                name='unique_product_color'
            )
        ]


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='محصول'
    )
    image = models.ImageField(
        upload_to='products/gallery/',
        verbose_name='تصویر'
    )
    alt_text = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='توضیح تصویر'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت'
    )

    def __str__(self):
        return f'تصویر {self.product.name}'

    class Meta:
        verbose_name = 'تصویر محصول'
        verbose_name_plural = 'تصاویر محصولات'
        ordering = ['id']


class ProductSpecification(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='specifications',
        verbose_name='محصول'
    )
    name = models.CharField(max_length=100, verbose_name='عنوان مشخصات')
    value = models.CharField(max_length=255, verbose_name='مقدار مشخصات')

    def __str__(self):
        return f'{self.product.name} - {self.name}'

    class Meta:
        verbose_name = 'مشخصات فنی محصول'
        verbose_name_plural = 'مشخصات فنی محصولات'
        ordering = ['id']
        constraints = [
            models.UniqueConstraint(
                fields=['product', 'name'],
                name='unique_product_specification'
            )
        ]


class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favorites',
        verbose_name='کاربر'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='favorited_by',
        verbose_name='محصول'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ افزودن'
    )

    def __str__(self):
        return f'{self.user} - {self.product.name}'

    class Meta:
        verbose_name = 'علاقه‌مندی'
        verbose_name_plural = 'علاقه‌مندی‌ها'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'product'],
                name='unique_user_favorite_product'
            )
        ]


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='کاربر'
    )
    image = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
        verbose_name='عکس پروفایل'
    )

    def __str__(self):
        return f'پروفایل {self.user.username}'

    class Meta:
        verbose_name = 'پروفایل کاربر'
        verbose_name_plural = 'پروفایل کاربران'


class Review(models.Model):
    RATING_CHOICES = [
        (1, '۱ ستاره'),
        (2, '۲ ستاره'),
        (3, '۳ ستاره'),
        (4, '۴ ستاره'),
        (5, '۵ ستاره'),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews',
        verbose_name='محصول'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='product_reviews',
        verbose_name='کاربر'
    )
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        default=5,
        verbose_name='امتیاز'
    )
    comment = models.TextField(
        max_length=1500,
        verbose_name='متن نظر'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت'
    )

    def __str__(self):
        return f'نظر {self.user} برای {self.product.name}'

    class Meta:
        verbose_name = 'نظر محصول'
        verbose_name_plural = 'نظرات محصولات'
        ordering = ['-created_at']


class DiscountCode(models.Model):
    code = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='کد تخفیف'
    )
    discount_percent = models.PositiveSmallIntegerField(
        verbose_name='درصد تخفیف'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال'
    )
    start_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='تاریخ شروع اعتبار'
    )
    end_date = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='تاریخ پایان اعتبار'
    )
    max_uses = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='حداکثر تعداد استفاده'
    )
    used_count = models.PositiveIntegerField(
        default=0,
        verbose_name='تعداد استفاده‌شده'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد'
    )

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.code} - {self.discount_percent}%'

    class Meta:
        verbose_name = 'کد تخفیف'
        verbose_name_plural = 'کدهای تخفیف'
        ordering = ['-created_at']


class Order(models.Model):

    STATUS_CHOICES = [
        ('pending', 'در انتظار بررسی'),
        ('confirmed', 'تأیید شده'),
        ('processing', 'در حال آماده‌سازی'),
        ('shipped', 'ارسال شده'),
        ('delivered', 'تحویل داده شده'),
        ('cancelled', 'لغو شده'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('cod', 'پرداخت در محل'),
        ('online', 'پرداخت غیرحضوری'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('pending', 'پرداخت نشده'),
        ('awaiting', 'در انتظار پرداخت'),
        ('paid', 'پرداخت شده'),
        ('failed', 'پرداخت ناموفق'),
    ]

    order_number = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        verbose_name='شماره سفارش'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='خریدار'
    )

    first_name = models.CharField(
        max_length=100,
        verbose_name='نام گیرنده'
    )

    last_name = models.CharField(
        max_length=100,
        verbose_name='نام خانوادگی گیرنده'
    )

    phone = models.CharField(
        max_length=20,
        verbose_name='شماره موبایل'
    )

    postal_code = models.CharField(
        max_length=20,
        verbose_name='کد پستی'
    )

    address = models.TextField(
        verbose_name='آدرس کامل'
    )

    description = models.TextField(
        blank=True,
        verbose_name='توضیحات سفارش'
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default='cod',
        verbose_name='روش پرداخت'
    )

    subtotal = models.PositiveBigIntegerField(
        default=0,
        verbose_name='جمع قیمت محصولات'
    )

    discount_code = models.ForeignKey(
        DiscountCode,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name='کد تخفیف'
    )

    discount_code_text = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='کد تخفیف ثبت‌شده'
    )

    discount_percent = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='درصد تخفیف سفارش'
    )

    discount_amount = models.PositiveBigIntegerField(
        default=0,
        verbose_name='مبلغ تخفیف'
    )

    shipping_cost = models.PositiveBigIntegerField(
        default=0,
        verbose_name='هزینه ارسال'
    )

    total_price = models.PositiveBigIntegerField(
        default=0,
        verbose_name='مبلغ نهایی سفارش'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='وضعیت سفارش'
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='pending',
        verbose_name='وضعیت پرداخت'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت سفارش'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='آخرین تغییر'
    )

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = uuid.uuid4().hex[:12].upper()

        super().save(*args, **kwargs)

    def __str__(self):
        return f'سفارش {self.order_number} - {self.user}'

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'
        ordering = ['-created_at']


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='سفارش'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='order_items',
        verbose_name='محصول'
    )

    product_name = models.CharField(
        max_length=200,
        verbose_name='نام محصول هنگام خرید'
    )

    color_name = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='رنگ انتخاب‌شده'
    )

    price = models.PositiveBigIntegerField(
        verbose_name='قیمت واحد هنگام خرید'
    )

    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name='تعداد'
    )

    total_price = models.PositiveBigIntegerField(
        verbose_name='مجموع قیمت'
    )

    def __str__(self):
        return f'{self.product_name} - سفارش {self.order.order_number}'

    class Meta:
        verbose_name = 'محصول سفارش'
        verbose_name_plural = 'محصولات سفارش'


class Notification(models.Model):

    TYPE_CHOICES = [
        ('order', 'سفارش'),
        ('payment', 'پرداخت'),
        ('discount', 'تخفیف'),
        ('general', 'اطلاعیه عمومی'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='کاربر'
    )

    title = models.CharField(
        max_length=200,
        verbose_name='عنوان اعلان'
    )

    message = models.TextField(
        verbose_name='متن اعلان'
    )

    notification_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='general',
        verbose_name='نوع اعلان'
    )

    link = models.CharField(
        max_length=500,
        blank=True,
        verbose_name='لینک مرتبط'
    )

    is_read = models.BooleanField(
        default=False,
        verbose_name='خوانده شده'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد'
    )

    def __str__(self):
        return f'{self.title} - {self.user}'

    class Meta:
        verbose_name = 'اعلان'
        verbose_name_plural = 'اعلان‌ها'
        ordering = ['-created_at']
        indexes = [
            models.Index(
                fields=['user', 'is_read', '-created_at'],
                name='notif_user_read_date_idx'
            )
        ]



class SupportTicket(models.Model):

    STATUS_CHOICES = [
        ('open', 'باز'),
        ('in_progress', 'در حال بررسی'),
        ('answered', 'پاسخ داده شده'),
        ('closed', 'بسته شده'),
    ]

    CATEGORY_CHOICES = [
        ('order', 'پیگیری سفارش'),
        ('payment', 'مشکل پرداخت'),
        ('product', 'مشکل محصول'),
        ('account', 'حساب کاربری'),
        ('shipping', 'ارسال و تحویل'),
        ('other', 'سایر موارد'),
    ]

    ticket_number = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        verbose_name='شماره تیکت'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_tickets',
        verbose_name='کاربر'
    )

    subject = models.CharField(
        max_length=200,
        verbose_name='موضوع درخواست'
    )

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='other',
        verbose_name='دسته‌بندی'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open',
        verbose_name='وضعیت درخواست'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='آخرین بروزرسانی'
    )

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            self.ticket_number = 'SUP-' + uuid.uuid4().hex[:10].upper()

        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.ticket_number} - {self.subject}'

    class Meta:
        verbose_name = 'درخواست پشتیبانی'
        verbose_name_plural = 'درخواست‌های پشتیبانی'
        ordering = ['-updated_at']


class SupportMessage(models.Model):

    ticket = models.ForeignKey(
        SupportTicket,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='درخواست پشتیبانی'
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_messages',
        verbose_name='فرستنده'
    )

    message = models.TextField(
        verbose_name='متن پیام'
    )

    is_admin_reply = models.BooleanField(
        default=False,
        verbose_name='پاسخ پشتیبانی'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ارسال'
    )

    def __str__(self):
        return f'پیام تیکت {self.ticket.ticket_number}'

    class Meta:
        verbose_name = 'پیام پشتیبانی'
        verbose_name_plural = 'پیام‌های پشتیبانی'
        ordering = ['created_at']


class ReviewVote(models.Model):

    VOTE_CHOICES = [
        ('like', 'لایک'),
        ('dislike', 'دیسلایک'),
    ]

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='votes',
        verbose_name='نظر'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='review_votes',
        verbose_name='کاربر'
    )

    vote = models.CharField(
        max_length=10,
        choices=VOTE_CHOICES,
        verbose_name='نوع رأی'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت رأی'
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='آخرین تغییر رأی'
    )

    def __str__(self):
        return f'{self.user} - {self.get_vote_display()} - {self.review}'

    class Meta:
        verbose_name = 'رأی نظر'
        verbose_name_plural = 'رأی‌های نظرات'
        constraints = [
            models.UniqueConstraint(
                fields=['review', 'user'],
                name='unique_user_review_vote'
            )
        ]


class ReviewImage(models.Model):

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='نظر'
    )

    image = models.ImageField(
        upload_to='reviews/',
        verbose_name='تصویر ارسالی کاربر'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ثبت'
    )

    def __str__(self):
        return f'تصویر نظر {self.review.id}'

    class Meta:
        verbose_name = 'تصویر نظر'
        verbose_name_plural = 'تصاویر نظرات'
        ordering = ['id']


