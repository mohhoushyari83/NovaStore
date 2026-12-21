
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Product, ProductColor
from .cart import Cart


def cart_detail(request):
    cart = Cart(request)

    return render(request, 'store/cart.html', {
        'cart': cart
    })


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

    # بررسی رنگ انتخاب‌شده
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

    # محاسبه تعداد همین محصول در سبد خرید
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
