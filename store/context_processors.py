def notifications_context(request):
    if request.user.is_authenticated:
        notifications = request.user.notifications.all()[:5]

        unread_notifications_count = (
            request.user.notifications
            .filter(is_read=False)
            .count()
        )

        return {
            'header_notifications': notifications,
            'unread_notifications_count': unread_notifications_count,
        }

    return {
        'header_notifications': [],
        'unread_notifications_count': 0,
    }