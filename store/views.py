
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .models import Product, Category, Favorite, Review


def home(request):
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()

    category_id = request.GET.get('category')
    search_query = request.GET.get('q', '').strip()

    selected_category = None

    if category_id:
        selected_category = get_object_or_404(
            Category,
            id=category_id
        )
        products = products.filter(category=selected_category)

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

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
        'search_query': search_query,
    }

    return render(request, 'store/home.html', context)


def product_detail(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    reviews = product.reviews.select_related('user').all()

    context = {
        'product': product,
        'reviews': reviews,
        'review_count': reviews.count(),
    }

    return render(request, 'store/product_detail.html', context)


@login_required
def add_review(request, product_id):
    if request.method != 'POST':
        return redirect('product_detail', product_id=product_id)

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    comment = request.POST.get('comment', '').strip()
    rating = request.POST.get('rating', '5')

    if not comment:
        messages.error(request, 'لطفاً متن نظر خود را وارد کنید.')
        return redirect('product_detail', product_id=product.id)

    if len(comment) > 1500:
        messages.error(request, 'متن نظر نباید بیشتر از ۱۵۰۰ کاراکتر باشد.')
        return redirect('product_detail', product_id=product.id)

    try:
        rating = int(rating)
    except (TypeError, ValueError):
        rating = 0

    if rating not in range(1, 6):
        messages.error(request, 'امتیاز انتخاب‌شده معتبر نیست.')
        return redirect('product_detail', product_id=product.id)

    Review.objects.create(
        product=product,
        user=request.user,
        rating=rating,
        comment=comment
    )

    messages.success(request, 'نظر شما با موفقیت ثبت شد.')
    return redirect('product_detail', product_id=product.id)
