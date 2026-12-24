
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Count
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django import forms

from .models import (
    Product,
    Category,
    Favorite,
    Review,
    ReviewVote,
    ReviewImage,
)


def calculate_discount(product):
    """
    محاسبه درصد تخفیف محصول بدون تغییر دیتابیس
    """
    if (
        product.discount_price
        and product.price
        and product.price > 0
        and product.discount_price < product.price
    ):
        product.discount_percentage = round(
            (product.price - product.discount_price)
            * 100
            / product.price
        )
    else:
        product.discount_percentage = 0

    return product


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

    for product in products:
        calculate_discount(product)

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

    calculate_discount(product)

    reviews = product.reviews.select_related(
        'user',
        'user__profile'
    ).prefetch_related(
        'images'
    ).annotate(
        like_count=Count(
            'votes',
            filter=Q(votes__vote='like')
        ),
        dislike_count=Count(
            'votes',
            filter=Q(votes__vote='dislike')
        )
    )

    user_votes = {}

    if request.user.is_authenticated:
        user_votes = {
            vote.review_id: vote.vote
            for vote in ReviewVote.objects.filter(
                user=request.user,
                review__product=product
            )
        }

    for review in reviews:
        review.user_vote = user_votes.get(review.id)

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
    uploaded_images = request.FILES.getlist('images')

    if not comment:
        messages.error(request, 'لطفاً متن نظر خود را وارد کنید.')
        return redirect('product_detail', product_id=product.id)

    if len(comment) > 1500:
        messages.error(
            request,
            'متن نظر نباید بیشتر از ۱۵۰۰ کاراکتر باشد.'
        )
        return redirect('product_detail', product_id=product.id)

    try:
        rating = int(rating)
    except (TypeError, ValueError):
        rating = 0

    if rating not in range(1, 6):
        messages.error(request, 'امتیاز انتخاب‌شده معتبر نیست.')
        return redirect('product_detail', product_id=product.id)

    if len(uploaded_images) > 3:
        messages.error(
            request,
            'حداکثر می‌توانید ۳ عکس برای هر نظر ارسال کنید.'
        )
        return redirect('product_detail', product_id=product.id)

    image_validator = forms.ImageField()

    for uploaded_image in uploaded_images:

        if uploaded_image.size > 5 * 1024 * 1024:
            messages.error(
                request,
                'حجم هر عکس نباید بیشتر از ۵ مگابایت باشد.'
            )
            return redirect('product_detail', product_id=product.id)

        try:
            image_validator.clean(uploaded_image)
        except forms.ValidationError:
            messages.error(
                request,
                'یکی از فایل‌های انتخاب‌شده تصویر معتبر نیست.'
            )
            return redirect('product_detail', product_id=product.id)

    review = Review.objects.create(
        product=product,
        user=request.user,
        rating=rating,
        comment=comment
    )

    for uploaded_image in uploaded_images:
        ReviewImage.objects.create(
            review=review,
            image=uploaded_image
        )

    messages.success(request, 'نظر شما با موفقیت ثبت شد.')

    return redirect('product_detail', product_id=product.id)


@login_required
@require_POST
def vote_review(request, review_id):
    review = get_object_or_404(
        Review.objects.select_related('product'),
        id=review_id
    )

    vote_value = request.POST.get('vote')

    if vote_value not in ('like', 'dislike'):
        messages.error(request, 'رأی انتخاب‌شده معتبر نیست.')
        return redirect(
            'product_detail',
            product_id=review.product_id
        )

    ReviewVote.objects.update_or_create(
        review=review,
        user=request.user,
        defaults={
            'vote': vote_value
        }
    )

    return redirect(
        'product_detail',
        product_id=review.product_id
    )
