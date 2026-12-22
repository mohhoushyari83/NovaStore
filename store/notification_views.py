
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Notification


@login_required
@require_POST
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    if (
        notification.link
        and url_has_allowed_host_and_scheme(
            notification.link,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure()
        )
    ):
        return redirect(notification.link)

    return redirect('home')


@login_required
@require_POST
def mark_all_notifications_read(request):
    request.user.notifications.filter(
        is_read=False
    ).update(is_read=True)

    return redirect('home')


@login_required
@require_POST
def delete_notification(request, notification_id):
    notification = get_object_or_404(
        Notification,
        id=notification_id,
        user=request.user
    )

    notification.delete()

    return redirect('home')


@login_required
@require_POST
def delete_all_notifications(request):
    request.user.notifications.all().delete()

    return redirect('home')
