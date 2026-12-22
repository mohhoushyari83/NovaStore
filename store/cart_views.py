
from decimal import Decimal, ROUND_HALF_UP

from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .models import Product, ProductColor, DiscountCode
from .cart import Cart


COUPON_SESSION_KEY = 'discount_code'


def check_discount_code(code):
    """بررسی اعتبار کد تخفیف."""
    if not code:
        return None

    try:
        discount = DiscountCode.objects.get(code__iexact=code.strip())
    except DiscountCode.DoesNotExist:
        return None

    now = timezone.now()

    if not discount.is_active:
        return None

    if discount.start_date and now < discount.start_date:
        return None

    if discount.end_date and now > discount.end_date:
        return None

    if discount.max_uses is not None:
        if discount.used_count >= discount.max_uses:
            return None

    if not 1 <= discount.discount_percent <= 100:
        return None

    return discount


def cart_detail(request):
    cart = Cart(request)
    subtotal = Decimal(str(cart.get_total_price()))

    applied_coupon = None

    saved_code = request.session.get(COUPON_SESSION_KEY)

    if saved_code and cart:
        applied_coupon = check_discount_code(saved_code)

        if applied_coupon is None:
            request.session.pop(COUPON_SESSION_KEY, None)
            messages.warning(
                request,
                'کد تخفیف قبلی دیگر معتبر نیست و حذف شد.'
            )

    elif saved_code:
        request.session.pop(COUPON_SESSION_KEY, None)

    discount_amount = Decimal('0')

    if applied_coupon:
        discount_amount = (
            subtotal * Decimal(applied_coupon.discount_percent) / Decimal('100')
        ).quantize(Decimal('1'), rounding=ROUND_HALF_UP)

    final_total = subtotal - discount_amount

    return render(request, 'store/cart.html', {
        'cart': cart,
        'subtotal': subtotal,
        'applied_coupon': applied_coupon,
        'discount_amount': discount_amount,
        'final_total': final_total,
    })


@login_required(login_url='login')
@require_POST
def apply_discount_code(request):
    cart = Cart(request)

    if not cart:
        messages.error(request, 'سبد خرید شما خالی است.')
        return redirect('cart_detail')

    code = request.POST.get('discount_code', '').strip().upper()

    if not code:
        messages.error(request, 'لطفاً کد تخفیف را وارد کنید.')
        return redirect('cart_detail')

    discount = check_discount_code(code)

    if discount is None:
        messages.error(
            request,
            'کد تخفیف واردشده نامعتبر، غیرفعال یا منقضی شده است.'
        )
        return redirect('cart_detail')

    request.session[COUPON_SESSION_KEY] = discount.code

    messages.success(
        request,
        f'کد تخفیف {discount.code} با موفقیت اعمال شد. '
        f'{discount.discount_percent} درصد تخفیف دریافت کردید.'
    )

    return redirect('cart_detail')


@login_required(login_url='login')
@require_POST
def remove_discount_code(request):
    request.session.pop(COUPON_SESSION_KEY, None)

    messages.success(request, 'کد تخفیف از سبد خرید حذف شد.')

    return redirect('cart_detail')


@login_required(login_url='login')
@require_POST
def cart_add(request, product_id):
    cart = Cart(request)

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    if product.stock <= 0:
        messages.error(
            request,
            'متأسفانه این محصول ناموجود است و امکان خرید آن وجود ندارد.'
        )
        return redirect('product_detail', product_id=product.id)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        messages.error(
            request,
            'لطفاً یک تعداد معتبر وارد کنید.'
        )
        return redirect('product_detail', product_id=product.id)

    if quantity < 1:
        messages.error(
            request,
            'تعداد محصول باید حداقل ۱ عدد باشد.'
        )
        return redirect('product_detail', product_id=product.id)

    color = None
    available_colors = product.colors.all()

    if available_colors.exists():
        color_id = request.POST.get('color_id')

        if not color_id:
            messages.error(
                request,
                'لطفاً رنگ محصول را انتخاب کنید.'
            )
            return redirect('product_detail', product_id=product.id)

        color = get_object_or_404(
            ProductColor,
            id=color_id,
            product=product
        )

    already_in_cart = 0

    for key, item in cart.cart.items():
        item_product_id = item.get('product_id')

        if item_product_id is None:
            item_product_id = str(key).split('_')[0]

        if str(item_product_id) == str(product.id):
            already_in_cart += int(item.get('quantity', 0))

    remaining = product.stock - already_in_cart

    if remaining <= 0:
        messages.warning(
            request,
            'تمام موجودی این محصول در سبد خرید شماست. '
            'برای خرید بیشتر، ابتدا تعداد آن را در سبد خرید بررسی کنید.'
        )
        return redirect('product_detail', product_id=product.id)

    if quantity > remaining:
        messages.error(
            request,
            f'تعداد درخواستی بیشتر از موجودی است. '
            f'فقط {remaining} عدد دیگر از این محصول موجود است.'
        )
        return redirect('product_detail', product_id=product.id)

    cart.add(
        product=product,
        quantity=quantity,
        color=color
    )

    messages.success(
        request,
        'محصول با موفقیت به سبد خرید اضافه شد.'
    )

    return redirect('cart_detail')


def cart_remove(request, product_id):
    cart = Cart(request)

    cart_key = (
        request.GET.get('cart_key')
        or request.POST.get('cart_key')
    )

    if cart_key:
        cart.remove_by_key(cart_key)
    else:
        product = get_object_or_404(
            Product,
            id=product_id
        )
        cart.remove(product)

    messages.success(
        request,
        'محصول از سبد خرید حذف شد.'
    )

    return redirect('cart_detail')
