
from django.shortcuts import render, get_object_or_404
from .models import Product, Category, Favorite


def home(request):
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()

    category_id = request.GET.get('category')
    selected_category = None

    if category_id:
        selected_category = get_object_or_404(
            Category,
            id=category_id
        )
        products = products.filter(category=selected_category)

    favorite_ids = []

    if request.user.is_authenticated:
        favorite_ids = list(
            Favorite.objects.filter(
                user=request.user
            ).values_list('product_id', flat=True)
        )

    context = {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'favorite_ids': favorite_ids,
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
