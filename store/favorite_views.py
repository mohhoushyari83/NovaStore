
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Product, Favorite


@login_required(login_url='login')
@require_POST
def favorite_toggle(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    favorite, created = Favorite.objects.get_or_create(
        user=request.user,
        product=product
    )

    if created:
        messages.success(
            request,
            'محصول به علاقه‌مندی‌های شما اضافه شد. ❤️'
        )
    else:
        favorite.delete()
        messages.success(
            request,
            'محصول از علاقه‌مندی‌های شما حذف شد.'
        )

    next_url = request.POST.get('next')

    if next_url:
        return redirect(next_url)

    return redirect('home')


@login_required(login_url='login')
def favorite_list(request):
    favorites = Favorite.objects.filter(
        user=request.user,
        product__is_active=True
    ).select_related('product', 'product__category')

    return render(
        request,
        'store/favorites.html',
        {'favorites': favorites}
    )
