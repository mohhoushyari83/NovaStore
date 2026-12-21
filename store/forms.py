from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm


class PersianUserCreationForm(UserCreationForm):

    username = forms.CharField(
        label='نام کاربری',
        max_length=150,
        help_text='یک نام کاربری برای حساب خود انتخاب کنید.',
        error_messages={
            'required': 'لطفاً نام کاربری را وارد کنید.',
            'unique': 'این نام کاربری قبلاً ثبت شده است.',
            'max_length': 'نام کاربری نباید بیشتر از ۱۵۰ حرف باشد.',
        },
        widget=forms.TextInput(attrs={
            'placeholder': 'نام کاربری دلخواه',
            'autocomplete': 'username',
            'dir': 'rtl',
        })
    )

    password1 = forms.CharField(
        label='رمز عبور',
        strip=False,
        help_text='رمز عبور باید حداقل ۸ کاراکتر باشد و خیلی ساده یا قابل حدس نباشد.',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'رمز عبور خود را وارد کنید',
            'autocomplete': 'new-password',
            'dir': 'rtl',
        })
    )

    password2 = forms.CharField(
        label='تکرار رمز عبور',
        strip=False,
        help_text='برای اطمینان، رمز عبور را دوباره وارد کنید.',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'رمز عبور را دوباره وارد کنید',
            'autocomplete': 'new-password',
            'dir': 'rtl',
        })
    )

    error_messages = {
        'password_mismatch': 'رمزهای عبور واردشده با یکدیگر مطابقت ندارند.',
    }

    class Meta(UserCreationForm.Meta):
        fields = ('username',)

    def clean_username(self):
        username = self.cleaned_data.get('username')
        User = get_user_model()

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                'این نام کاربری قبلاً استفاده شده است. لطفاً نام دیگری انتخاب کنید.'
            )

        return username