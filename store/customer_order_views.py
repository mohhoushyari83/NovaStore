
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404

from .models import Order


@login_required
def customer_order_list(request):
    orders = (
        Order.objects
        .filter(user=request.user)
        .prefetch_related('items')
        .order_by('-created_at')
    )

    return render(
        request,
        'store/customer_orders.html',
        {
            'orders': orders,
        }
    )


@login_required
def customer_order_detail(request, order_number):
    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        order_number=order_number,
        user=request.user,
    )

    status_steps = [
        ('pending', 'ثبت سفارش'),
        ('confirmed', 'تأیید سفارش'),
        ('processing', 'آماده‌سازی'),
        ('shipped', 'ارسال سفارش'),
        ('delivered', 'تحویل سفارش'),
    ]

    status_order = [
        'pending',
        'confirmed',
        'processing',
        'shipped',
        'delivered',
    ]

    current_status_index = (
        status_order.index(order.status)
        if order.status in status_order
        else -1
    )

    return render(
        request,
        'store/customer_order_detail.html',
        {
            'order': order,
            'status_steps': status_steps,
            'current_status_index': current_status_index,
        }
    )
