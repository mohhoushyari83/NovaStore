
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, PasswordResetForm


User = get_user_model()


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

    email = forms.EmailField(
        label='آدرس ایمیل',
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'example@gmail.com',
            'autocomplete': 'email',
            'dir': 'ltr',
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
        model = User
        fields = ('username', 'email')

    def clean_username(self):
        username = self.cleaned_data.get('username')

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                'این نام کاربری قبلاً استفاده شده است. لطفاً نام دیگری انتخاب کنید.'
            )

        return username

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'این ایمیل قبلاً در نوا استور ثبت شده است.'
            )

        return email


class PersianPasswordResetForm(PasswordResetForm):

    username = forms.CharField(
        label='نام کاربری',
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'placeholder': 'نام کاربری حساب شما',
            'autocomplete': 'username',
            'dir': 'rtl',
        })
    )

    email = forms.EmailField(
        label='آدرس ایمیل',
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'example@gmail.com',
            'autocomplete': 'email',
            'dir': 'ltr',
        })
    )

    def clean_username(self):
        return self.cleaned_data['username'].strip()

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()

    def get_users(self, email):
        username = self.cleaned_data.get('username', '')

        users = User.objects.filter(
            username__iexact=username,
            email__iexact=email,
            is_active=True
        )

        for user in users:
            if user.has_usable_password():
                yield user


class CheckoutForm(forms.Form):

    PAYMENT_METHOD_CHOICES = [
        ('cod', 'پرداخت در محل (هنگام تحویل سفارش)'),
        ('online', 'پرداخت غیرحضوری (فعلاً بدون درگاه بانکی)'),
    ]

    first_name = forms.CharField(
        label='نام',
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'نام خود را وارد کنید',
            'class': 'form-control',
        })
    )

    last_name = forms.CharField(
        label='نام خانوادگی',
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'نام خانوادگی خود را وارد کنید',
            'class': 'form-control',
        })
    )

    phone = forms.CharField(
        label='شماره موبایل',
        max_length=20,
        widget=forms.TextInput(attrs={
            'placeholder': 'شماره تماس',
            'class': 'form-control',
            'dir': 'ltr',
        })
    )

    postal_code = forms.CharField(
        label='کد پستی',
        max_length=20,
        widget=forms.TextInput(attrs={
            'placeholder': 'کد پستی',
            'class': 'form-control',
            'dir': 'ltr',
        })
    )

    address = forms.CharField(
        label='آدرس کامل',
        widget=forms.Textarea(attrs={
            'placeholder': 'استان، شهر، خیابان، کوچه و پلاک',
            'class': 'form-control',
            'rows': 4,
        })
    )

    description = forms.CharField(
        label='توضیحات سفارش',
        required=False,
        widget=forms.Textarea(attrs={
            'placeholder': 'توضیحات اضافی برای سفارش (اختیاری)',
            'class': 'form-control',
            'rows': 3,
        })
    )

    payment_method = forms.ChoiceField(
        label='روش پرداخت',
        choices=PAYMENT_METHOD_CHOICES,
        initial='cod',
        widget=forms.RadioSelect
    )

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()

        if len(phone) < 7:
            raise forms.ValidationError(
                'شماره تماس واردشده معتبر نیست.'
            )

        return phone
