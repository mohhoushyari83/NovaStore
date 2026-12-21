
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required

from .models import Product
from .cart import Cart


def cart_detail(request):
    cart = Cart(request)

    return render(request, 'store/cart.html', {
        'cart': cart,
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

    cart.add(product=product, quantity=1)

    return redirect('cart_detail')


def cart_remove(request, product_id):
    cart = Cart(request)

    product = get_object_or_404(
        Product,
        id=product_id
    )

    cart.remove(product)

    return redirect('cart_detail')
