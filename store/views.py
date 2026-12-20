
from django.shortcuts import render


def home(request):

    products = [
        {
            'name': 'هدفون بی‌سیم حرفه‌ای',
            'price': 4500000,
            'discount_price': 3290000,
            'image': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600',
            'discount': 27,
        },
        {
            'name': 'ساعت هوشمند',
            'price': 6200000,
            'discount_price': 4790000,
            'image': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600',
            'discount': 23,
        },
        {
            'name': 'کفش ورزشی نایک',
            'price': 5800000,
            'discount_price': 4190000,
            'image': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600',
            'discount': 28,
        },
        {
            'name': 'کوله پشتی مدرن',
            'price': 3500000,
            'discount_price': 2750000,
            'image': 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=600',
            'discount': 21,
        },
    ]

    context = {
        'products': products,
    }

    return render(request, 'store/home.html', context)
