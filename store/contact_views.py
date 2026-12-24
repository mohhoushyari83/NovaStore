from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect

from .models import SupportTicket, SupportMessage


def contact(request):
    if request.method == 'POST':

        if not request.user.is_authenticated:
            messages.info(
                request,
                'برای ارسال پیام ابتدا وارد حساب کاربری خود شوید.'
            )
            return redirect('login')

        subject = request.POST.get('subject', '').strip()
        category = request.POST.get('category', 'other').strip()
        message = request.POST.get('message', '').strip()

        valid_categories = [
            choice[0] for choice in SupportTicket.CATEGORY_CHOICES
        ]

        if not subject or not message:
            messages.error(
                request,
                'لطفاً موضوع و متن پیام را وارد کنید.'
            )
        elif len(subject) > 200:
            messages.error(
                request,
                'موضوع پیام نباید بیشتر از ۲۰۰ کاراکتر باشد.'
            )
        elif category not in valid_categories:
            messages.error(
                request,
                'دسته‌بندی انتخاب‌شده معتبر نیست.'
            )
        else:
            with transaction.atomic():
                ticket = SupportTicket.objects.create(
                    user=request.user,
                    subject=subject,
                    category=category,
                )

                SupportMessage.objects.create(
                    ticket=ticket,
                    sender=request.user,
                    message=message,
                    is_admin_reply=False,
                )

            messages.success(
                request,
                'پیام شما با موفقیت ثبت شد. تیم پشتیبانی به‌زودی آن را بررسی می‌کند.'
            )

            return redirect(
                'support_ticket_detail',
                ticket_id=ticket.pk
            )

    return render(request, 'store/contact.html')