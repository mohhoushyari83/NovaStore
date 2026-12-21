
from django.shortcuts import render, get_object_or_404
from .models import Product


def home(request):
    products = Product.objects.filter(is_active=True)

    context = {
        'products': products,
    }

    return render(request, 'store/home.html', context)


def product_detail(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    context = {
        'product': product,
    }

    return render(request, 'store/product_detail.html', context)
