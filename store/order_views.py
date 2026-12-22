import os
from io import BytesIO
from decimal import Decimal, ROUND_HALF_UP
from xml.sax.saxutils import escape

import arabic_reshaper
from bidi.algorithm import get_display

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.utils import timezone
from django.urls import reverse

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from .models import (
    Product,
    ProductColor,
    DiscountCode,
    Order,
    OrderItem,
    Notification,
)
from .forms import CheckoutForm
from .cart import Cart


COUPON_SESSION_KEY = 'discount_code'

# رنگ‌های اصلی نوا استور
PURPLE = colors.HexColor('#6D4AFF')
DARK_PURPLE = colors.HexColor('#24164D')
LIGHT_PURPLE = colors.HexColor('#F3F0FF')
PALE_PURPLE = colors.HexColor('#F8F6FF')
BORDER_PURPLE = colors.HexColor('#DED6FF')
DARK_TEXT = colors.HexColor('#29243D')
GRAY_TEXT = colors.HexColor('#77718A')
GREEN = colors.HexColor('#16A34A')
RED = colors.HexColor('#DC2626')
ORANGE = colors.HexColor('#D97706')


def calculate_discount(subtotal, percent):
    return (
        subtotal * Decimal(percent) / Decimal('100')
    ).quantize(Decimal('1'), rounding=ROUND_HALF_UP)


def persian_text(value):
    text = str(value) if value is not None else ''
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped, base_dir='R')


def money(value):
    return f'{int(value or 0):,} تومان'


@login_required(login_url='login')
def checkout(request):
    cart = Cart(request)

    if not cart:
        messages.warning(request, 'سبد خرید شما خالی است.')
        return redirect('cart_detail')

    form = CheckoutForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        try:
            with transaction.atomic():

                cart_items = list(cart.cart.items())
                product_ids = set()

                for cart_key, item in cart_items:
                    product_id = item.get('product_id')

                    if product_id is None:
                        product_id = str(cart_key).split('_')[0]

                    product_ids.add(int(product_id))

                products = Product.objects.select_for_update().filter(
                    id__in=product_ids
                )

                products_dict = {
                    product.id: product
                    for product in products
                }

                order_items = []
                product_quantities = {}
                subtotal = Decimal('0')

                for cart_key, item in cart_items:

                    product_id = item.get('product_id')

                    if product_id is None:
                        product_id = str(cart_key).split('_')[0]

                    product_id = int(product_id)
                    product = products_dict.get(product_id)

                    if product is None or not product.is_active:
                        messages.error(
                            request,
                            'یکی از محصولات سبد خرید دیگر قابل سفارش نیست.'
                        )
                        return redirect('cart_detail')

                    quantity = int(item.get('quantity', 0))

                    if quantity < 1:
                        messages.error(
                            request,
                            'تعداد یکی از محصولات معتبر نیست.'
                        )
                        return redirect('cart_detail')

                    product_quantities[product_id] = (
                        product_quantities.get(product_id, 0) + quantity
                    )

                    color = None
                    color_id = item.get('color_id')

                    if color_id:
                        color = ProductColor.objects.filter(
                            id=color_id,
                            product=product
                        ).first()

                        if color is None:
                            messages.error(
                                request,
                                'رنگ یکی از محصولات دیگر معتبر نیست.'
                            )
                            return redirect('cart_detail')

                    price = (
                        product.discount_price
                        if product.discount_price
                        else product.price
                    )

                    item_total = price * quantity
                    subtotal += Decimal(str(item_total))

                    order_items.append({
                        'product': product,
                        'product_name': product.name,
                        'color_name': color.name if color else '',
                        'price': price,
                        'quantity': quantity,
                        'total_price': item_total,
                    })

                for product_id, quantity in product_quantities.items():
                    product = products_dict[product_id]

                    if product.stock < quantity:
                        messages.error(
                            request,
                            f'موجودی محصول «{product.name}» کافی نیست. '
                            f'موجودی فعلی: {product.stock}'
                        )
                        return redirect('cart_detail')

                discount = None
                discount_code = request.session.get(COUPON_SESSION_KEY)

                if discount_code:
                    discount = DiscountCode.objects.select_for_update().filter(
                        code__iexact=discount_code
                    ).first()

                    now = timezone.now()

                    if (
                        discount is None
                        or not discount.is_active
                        or (
                            discount.start_date
                            and now < discount.start_date
                        )
                        or (
                            discount.end_date
                            and now > discount.end_date
                        )
                        or (
                            discount.max_uses is not None
                            and discount.used_count >= discount.max_uses
                        )
                        or not 1 <= discount.discount_percent <= 100
                    ):
                        messages.error(
                            request,
                            'کد تخفیف دیگر معتبر نیست. لطفاً دوباره سبد خرید را بررسی کنید.'
                        )
                        return redirect('cart_detail')

                discount_percent = (
                    discount.discount_percent if discount else 0
                )

                discount_amount = calculate_discount(
                    subtotal,
                    discount_percent
                )

                shipping_cost = Decimal('0')
                total_price = subtotal - discount_amount + shipping_cost

                payment_method = form.cleaned_data['payment_method']

                if payment_method == 'online':
                    payment_status = 'awaiting'
                else:
                    payment_status = 'pending'

                order = Order.objects.create(
                    user=request.user,
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                    phone=form.cleaned_data['phone'],
                    postal_code=form.cleaned_data['postal_code'],
                    address=form.cleaned_data['address'],
                    description=form.cleaned_data['description'],
                    payment_method=payment_method,
                    payment_status=payment_status,
                    subtotal=int(subtotal),
                    discount_code=discount,
                    discount_code_text=discount.code if discount else '',
                    discount_percent=discount_percent,
                    discount_amount=int(discount_amount),
                    shipping_cost=int(shipping_cost),
                    total_price=int(total_price),
                )

                for item in order_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item['product'],
                        product_name=item['product_name'],
                        color_name=item['color_name'],
                        price=item['price'],
                        quantity=item['quantity'],
                        total_price=item['total_price'],
                    )

                for product_id, quantity in product_quantities.items():
                    product = products_dict[product_id]
                    product.stock -= quantity
                    product.save(update_fields=['stock'])

                if discount:
                    discount.used_count += 1
                    discount.save(update_fields=['used_count'])

                # ایجاد اعلان ثبت سفارش برای کاربر
                Notification.objects.create(
                    user=request.user,
                    title='سفارش شما ثبت شد',
                    message=(
                        f'سفارش شماره {order.order_number} با موفقیت ثبت شد. '
                        f'مبلغ نهایی سفارش: {money(order.total_price)}'
                    ),
                    notification_type='order',
                    link=reverse(
                        'order_success',
                        kwargs={'order_number': order.order_number}
                    ),
                )

            cart.clear()
            request.session.pop(COUPON_SESSION_KEY, None)

            messages.success(
                request,
                'سفارش شما با موفقیت ثبت شد.'
            )

            return redirect(
                'order_success',
                order_number=order.order_number
            )

        except (ValueError, TypeError):
            messages.error(
                request,
                'اطلاعات سبد خرید معتبر نیست. لطفاً دوباره بررسی کنید.'
            )
            return redirect('cart_detail')

    subtotal = Decimal(str(cart.get_total_price()))

    applied_coupon = None
    saved_code = request.session.get(COUPON_SESSION_KEY)

    if saved_code:
        applied_coupon = DiscountCode.objects.filter(
            code__iexact=saved_code,
            is_active=True
        ).first()

        if applied_coupon:
            now = timezone.now()

            if (
                (applied_coupon.start_date and now < applied_coupon.start_date)
                or (applied_coupon.end_date and now > applied_coupon.end_date)
                or (
                    applied_coupon.max_uses is not None
                    and applied_coupon.used_count >= applied_coupon.max_uses
                )
            ):
                applied_coupon = None

    discount_percent = (
        applied_coupon.discount_percent if applied_coupon else 0
    )

    discount_amount = calculate_discount(
        subtotal,
        discount_percent
    )

    total_price = subtotal - discount_amount

    return render(request, 'store/checkout.html', {
        'form': form,
        'cart': cart,
        'subtotal': subtotal,
        'applied_coupon': applied_coupon,
        'discount_amount': discount_amount,
        'shipping_cost': 0,
        'total_price': total_price,
    })


@login_required(login_url='login')
def order_success(request, order_number):
    order = get_object_or_404(
        Order,
        order_number=order_number,
        user=request.user
    )

    order_items = OrderItem.objects.filter(order=order)

    return render(
        request,
        'store/order_success.html',
        {
            'order': order,
            'order_items': order_items,
        }
    )


@login_required(login_url='login')
def download_order_pdf(request, order_number):

    order = get_object_or_404(
        Order,
        order_number=order_number,
        user=request.user
    )

    font_path = os.path.join(
        settings.BASE_DIR,
        'static',
        'fonts',
        'Vazirmatn-Regular.ttf'
    )

    if not os.path.exists(font_path):
        return HttpResponse(
            'فایل فونت فارسی پیدا نشد.',
            status=500
        )

    if 'Vazirmatn' not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(
            TTFont('Vazirmatn', font_path)
        )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=35,
        bottomMargin=55,
        title=f'NOVA STORE - Invoice {order.order_number}',
        author='NOVA STORE',
    )

    styles = getSampleStyleSheet()

    # استایل‌های متنی
    normal_style = ParagraphStyle(
        'NovaNormal',
        parent=styles['Normal'],
        fontName='Vazirmatn',
        fontSize=9,
        leading=17,
        alignment=TA_RIGHT,
        textColor=DARK_TEXT,
    )

    small_style = ParagraphStyle(
        'NovaSmall',
        parent=normal_style,
        fontSize=8,
        leading=14,
        textColor=GRAY_TEXT,
    )

    center_style = ParagraphStyle(
        'NovaCenter',
        parent=normal_style,
        alignment=TA_CENTER,
    )

    white_style = ParagraphStyle(
        'NovaWhite',
        parent=normal_style,
        alignment=TA_CENTER,
        textColor=colors.white,
        fontSize=9,
    )

    brand_style = ParagraphStyle(
        'NovaBrand',
        parent=normal_style,
        alignment=TA_CENTER,
        textColor=colors.white,
        fontSize=23,
        leading=30,
    )

    subtitle_style = ParagraphStyle(
        'NovaSubtitle',
        parent=normal_style,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#E5DEFF'),
        fontSize=10,
        leading=18,
    )

    section_style = ParagraphStyle(
        'NovaSection',
        parent=normal_style,
        textColor=colors.white,
        fontSize=10,
        leading=18,
        alignment=TA_RIGHT,
    )

    total_style = ParagraphStyle(
        'NovaTotal',
        parent=normal_style,
        textColor=PURPLE,
        fontSize=12,
        leading=21,
    )

    def paragraph(value, style=normal_style):
        safe_value = escape(str(value))
        return Paragraph(persian_text(safe_value), style)

    def section_heading(title):
        table = Table(
            [[paragraph(title, section_style)]],
            colWidths=[515],
        )

        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), DARK_PURPLE),
            ('LINEBEFORE', (0, 0), (0, -1), 4, PURPLE),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ]))

        return table

    def draw_footer(canvas, doc):
        canvas.saveState()

        page_width, page_height = A4

        canvas.setStrokeColor(BORDER_PURPLE)
        canvas.setLineWidth(0.7)
        canvas.line(40, 38, page_width - 40, 38)

        canvas.setFont('Vazirmatn', 8)
        canvas.setFillColor(GRAY_TEXT)

        canvas.drawString(
            40,
            24,
            'NOVA STORE',
        )

        canvas.drawRightString(
            page_width - 40,
            24,
            f'Page {doc.page}',
        )

        canvas.restoreState()

    story = []

    # سربرگ اصلی برند
    brand_table = Table(
        [[
            paragraph('NOVA STORE', brand_style)
        ], [
            paragraph('فروشگاه اینترنتی نوا استور', subtitle_style)
        ], [
            paragraph('فاکتور رسمی سفارش', white_style)
        ]],
        colWidths=[515],
    )

    brand_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK_PURPLE),
        ('BOX', (0, 0), (-1, -1), 1, PURPLE),
        ('LINEBELOW', (0, -1), (-1, -1), 3, PURPLE),
        ('TOPPADDING', (0, 0), (-1, 0), 16),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 2),
        ('TOPPADDING', (0, 1), (-1, 1), 0),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 3),
        ('TOPPADDING', (0, 2), (-1, 2), 2),
        ('BOTTOMPADDING', (0, 2), (-1, 2), 14),
    ]))

    story.append(brand_table)
    story.append(Spacer(1, 15))

    # شماره و تاریخ سفارش
    created_date = timezone.localtime(order.created_at).strftime(
        '%Y/%m/%d - %H:%M'
    )

    order_info = Table(
        [
            [
                paragraph(order.order_number, center_style),
                paragraph('شماره سفارش', small_style),
            ],
            [
                paragraph(created_date, center_style),
                paragraph('تاریخ ثبت سفارش', small_style),
            ],
        ],
        colWidths=[300, 215],
    )

    order_info.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), LIGHT_PURPLE),
        ('BOX', (0, 0), (-1, -1), 0.8, BORDER_PURPLE),
        ('INNERGRID', (0, 0), (-1, -1), 0.4, BORDER_PURPLE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
    ]))

    story.append(order_info)
    story.append(Spacer(1, 18))

    # مشخصات خریدار
    story.append(section_heading('مشخصات خریدار'))
    story.append(Spacer(1, 7))

    customer_rows = [
        [paragraph(f'نام و نام خانوادگی: {order.first_name} {order.last_name}')],
        [paragraph(f'شماره تماس: {order.phone}')],
        [paragraph(f'کد پستی: {order.postal_code}')],
        [paragraph(f'نشانی: {order.address}')],
    ]

    if order.description:
        customer_rows.append([
            paragraph(f'توضیحات: {order.description}')
        ])

    customer_table = Table(
        customer_rows,
        colWidths=[515],
    )

    customer_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PALE_PURPLE),
        ('BOX', (0, 0), (-1, -1), 0.8, BORDER_PURPLE),
        ('LINEBELOW', (0, 0), (-1, -2), 0.3, BORDER_PURPLE),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
    ]))

    story.append(customer_table)
    story.append(Spacer(1, 18))

    # جدول محصولات
    story.append(section_heading('جزئیات محصولات سفارش'))
    story.append(Spacer(1, 7))

    product_data = [[
        paragraph('مبلغ کل', white_style),
        paragraph('تعداد', white_style),
        paragraph('قیمت واحد', white_style),
        paragraph('رنگ', white_style),
        paragraph('نام محصول', white_style),
    ]]

    order_items = OrderItem.objects.filter(order=order)

    for item in order_items:
        product_data.append([
            paragraph(money(item.total_price), small_style),
            paragraph(item.quantity, center_style),
            paragraph(money(item.price), small_style),
            paragraph(item.color_name or '-', small_style),
            paragraph(item.product_name, normal_style),
        ])

    product_table = Table(
        product_data,
        colWidths=[90, 45, 95, 65, 220],
        repeatRows=1,
    )

    product_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PURPLE),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
            colors.white,
            PALE_PURPLE,
        ]),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_PURPLE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
    ]))

    story.append(product_table)
    story.append(Spacer(1, 18))

    # خلاصه مبالغ
    story.append(section_heading('خلاصه مبالغ'))
    story.append(Spacer(1, 7))

    financial_rows = [
        [
            paragraph(money(order.subtotal)),
            paragraph('جمع محصولات'),
        ],
        [
            paragraph(money(order.discount_amount)),
            paragraph('مبلغ تخفیف'),
        ],
        [
            paragraph(money(order.shipping_cost)),
            paragraph('هزینه ارسال'),
        ],
    ]

    if order.discount_code_text:
        financial_rows.insert(
            1,
            [
                paragraph(order.discount_code_text),
                paragraph('کد تخفیف استفاده‌شده'),
            ]
        )

    financial_rows.append([
        paragraph(money(order.total_price), total_style),
        paragraph('مبلغ نهایی قابل پرداخت', total_style),
    ])

    financial_table = Table(
        financial_rows,
        colWidths=[250, 265],
    )

    financial_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -2), PALE_PURPLE),
        ('BACKGROUND', (0, -1), (-1, -1), LIGHT_PURPLE),
        ('BOX', (0, 0), (-1, -1), 0.8, BORDER_PURPLE),
        ('LINEABOVE', (0, -1), (-1, -1), 1.8, PURPLE),
        ('INNERGRID', (0, 0), (-1, -1), 0.4, BORDER_PURPLE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
    ]))

    story.append(financial_table)
    story.append(Spacer(1, 18))

    # وضعیت سفارش و پرداخت
    story.append(section_heading('وضعیت سفارش و پرداخت'))
    story.append(Spacer(1, 7))

    status_colors = {
        'pending': ORANGE,
        'confirmed': colors.HexColor('#0891B2'),
        'processing': PURPLE,
        'shipped': colors.HexColor('#2563EB'),
        'delivered': GREEN,
        'cancelled': RED,
    }

    payment_status_colors = {
        'pending': ORANGE,
        'awaiting': colors.HexColor('#2563EB'),
        'paid': GREEN,
        'failed': RED,
    }

    order_status_style = ParagraphStyle(
        'OrderStatus',
        parent=normal_style,
        textColor=status_colors.get(order.status, DARK_TEXT),
    )

    payment_status_style = ParagraphStyle(
        'PaymentStatus',
        parent=normal_style,
        textColor=payment_status_colors.get(
            order.payment_status,
            DARK_TEXT
        ),
    )

    payment_rows = [
        [
            paragraph(order.get_payment_method_display()),
            paragraph('روش پرداخت'),
        ],
        [
            paragraph(
                order.get_payment_status_display(),
                payment_status_style
            ),
            paragraph('وضعیت پرداخت'),
        ],
        [
            paragraph(
                order.get_status_display(),
                order_status_style
            ),
            paragraph('وضعیت سفارش'),
        ],
    ]

    payment_table = Table(
        payment_rows,
        colWidths=[250, 265],
    )

    payment_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), PALE_PURPLE),
        ('BOX', (0, 0), (-1, -1), 0.8, BORDER_PURPLE),
        ('INNERGRID', (0, 0), (-1, -1), 0.4, BORDER_PURPLE),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 9),
    ]))

    story.append(payment_table)
    story.append(Spacer(1, 25))

    # پیام پایانی
    thank_style = ParagraphStyle(
        'ThankYou',
        parent=normal_style,
        alignment=TA_CENTER,
        fontSize=11,
        leading=22,
        textColor=PURPLE,
    )

    story.append(
        paragraph(
            'از اعتماد و خرید شما سپاسگزاریم.',
            thank_style
        )
    )

    story.append(
        paragraph(
            'NOVA STORE | تجربه‌ای متفاوت از خرید آنلاین',
            ParagraphStyle(
                'BrandFooter',
                parent=small_style,
                alignment=TA_CENTER,
                textColor=GRAY_TEXT,
            )
        )
    )

    # ساخت فایل PDF
    document.build(
        story,
        onFirstPage=draw_footer,
        onLaterPages=draw_footer,
    )

    pdf = buffer.getvalue()
    buffer.close()

    response = HttpResponse(
        pdf,
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="NovaStore-Invoice-{order.order_number}.pdf"'
    )

    return response