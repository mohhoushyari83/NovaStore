
from django.shortcuts import render


def home(request):

    products = [
        {
            'name': 'Wireless Headphones',
            'price': 120,
            'discount_price': 89,
            'image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600',
            'discount': 25,
        },
        {
            'name': 'Smart Watch',
            'price': 180,
            'discount_price': 139,
            'image': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600',
            'discount': 23,
        },
        {
            'name': 'Running Shoes',
            'price': 150,
            'discount_price': 110,
            'image': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600',
            'discount': 27,
        },
        {
            'name': 'Modern Backpack',
            'price': 95,
            'discount_price': 75,
            'image': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=600',
            'discount': 21,
        },
    ]

    context = {
        'products': products,
    }

    return render(request, 'store/home.html', context)
