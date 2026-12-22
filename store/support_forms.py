
from django import forms

from .models import SupportTicket, SupportMessage


class SupportTicketForm(forms.ModelForm):
    initial_message = forms.CharField(
        label='شرح مشکل',
        widget=forms.Textarea(attrs={
            'rows': 6,
            'placeholder': 'مشکل یا درخواست خود را با جزئیات توضیح دهید...',
        }),
        error_messages={
            'required': 'لطفاً شرح مشکل خود را وارد کنید.',
        }
    )

    class Meta:
        model = SupportTicket
        fields = ('subject', 'category')
        labels = {
            'subject': 'موضوع درخواست',
            'category': 'دسته‌بندی درخواست',
        }
        widgets = {
            'subject': forms.TextInput(attrs={
                'placeholder': 'مثلاً مشکل در ثبت سفارش',
            }),
            'category': forms.Select(),
        }


class SupportReplyForm(forms.ModelForm):
    class Meta:
        model = SupportMessage
        fields = ('message',)
        labels = {
            'message': 'متن پیام',
        }
        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'پیام خود را بنویسید...',
            }),
        }
        error_messages = {
            'message': {
                'required': 'لطفاً متن پیام را وارد کنید.',
            }
        }
