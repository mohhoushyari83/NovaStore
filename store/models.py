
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
