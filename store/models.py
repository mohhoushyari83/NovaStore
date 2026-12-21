
from django.db import models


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

    name = models.CharField(
        max_length=200,
        verbose_name='نام محصول'
    )

    description = models.TextField(
        verbose_name='توضیحات محصول'
    )

    price = models.PositiveIntegerField(
        verbose_name='قیمت اصلی'
    )

    discount_price = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='قیمت با تخفیف'
    )

    image = models.ImageField(
        upload_to='products/',
        verbose_name='تصویر محصول'
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال'
    )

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
