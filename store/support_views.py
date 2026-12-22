
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse

from .models import SupportTicket, SupportMessage, Notification
from .support_forms import SupportTicketForm, SupportReplyForm


@login_required
def support_ticket_list(request):
    tickets = SupportTicket.objects.filter(
        user=request.user
    ).prefetch_related('messages')

    return render(
        request,
        'store/support/ticket_list.html',
        {'tickets': tickets}
    )


@login_required
def support_ticket_create(request):
    if request.method == 'POST':
        form = SupportTicketForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                ticket = form.save(commit=False)
                ticket.user = request.user
                ticket.save()

                SupportMessage.objects.create(
                    ticket=ticket,
                    sender=request.user,
                    message=form.cleaned_data['initial_message'],
                    is_admin_reply=False,
                )

            messages.success(
                request,
                'درخواست پشتیبانی شما با موفقیت ثبت شد.'
            )

            return redirect(
                'support_ticket_detail',
                ticket_id=ticket.pk
            )
    else:
        form = SupportTicketForm()

    return render(
        request,
        'store/support/ticket_create.html',
        {'form': form}
    )


@login_required
def support_ticket_detail(request, ticket_id):
    ticket = get_object_or_404(
        SupportTicket.objects.prefetch_related('messages__sender'),
        pk=ticket_id,
        user=request.user,
    )

    if request.method == 'POST':
        if ticket.status == 'closed':
            messages.error(
                request,
                'این درخواست بسته شده و امکان ارسال پیام جدید وجود ندارد.'
            )
            return redirect(
                'support_ticket_detail',
                ticket_id=ticket.pk
            )

        form = SupportReplyForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                reply = form.save(commit=False)
                reply.ticket = ticket
                reply.sender = request.user
                reply.is_admin_reply = False
                reply.save()

                ticket.status = 'open'
                ticket.save(update_fields=['status', 'updated_at'])

            messages.success(
                request,
                'پیام شما با موفقیت ارسال شد.'
            )

            return redirect(
                'support_ticket_detail',
                ticket_id=ticket.pk
            )
    else:
        form = SupportReplyForm()

    return render(
        request,
        'store/support/ticket_detail.html',
        {
            'ticket': ticket,
            'form': form,
        }
    )
