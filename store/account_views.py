
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.password_validation import validate_password
from django import forms
from django.views.decorators.http import require_POST

from .forms import PersianUserCreationForm


User = get_user_model()


class PersianPasswordResetForm(forms.Form):

    username = forms.CharField(
        label='نام کاربری',
        max_length=150,
    )

    email = forms.EmailField(
        label='آدرس ایمیل',
    )

    password1 = forms.CharField(
        label='رمز عبور جدید',
        widget=forms.PasswordInput,
    )

    password2 = forms.CharField(
        label='تکرار رمز عبور جدید',
        widget=forms.PasswordInput,
    )

    def clean(self):
        cleaned_data = super().clean()

        username = cleaned_data.get('username', '').strip()
        email = cleaned_data.get('email', '').strip().lower()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if username and email:
            self.user = User.objects.filter(
                username__iexact=username,
                email__iexact=email,
                is_active=True,
            ).first()

            if not self.user:
                raise forms.ValidationError(
                    'نام کاربری یا ایمیل صحیح نیست.'
                )

        if password1 and password2:
            if password1 != password2:
                self.add_error(
                    'password2',
                    'رمزهای عبور با یکدیگر مطابقت ندارند.'
                )
            elif self.user:
                try:
                    validate_password(password1, self.user)
                except forms.ValidationError as error:
                    self.add_error('password1', error)

        return cleaned_data


def signup(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = PersianUserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')

    else:
        form = PersianUserCreationForm()

    return render(request, 'store/signup.html', {'form': form})


def password_reset(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = PersianPasswordResetForm(request.POST)

        if form.is_valid():
            user = form.user
            user.set_password(form.cleaned_data['password1'])
            user.save()

            login(
                request,
                user,
                backend='django.contrib.auth.backends.ModelBackend'
            )

            return redirect('password_reset_complete')

    else:
        form = PersianPasswordResetForm()

    return render(
        request,
        'store/password_reset.html',
        {'form': form}
    )


@require_POST
def user_logout(request):
    logout(request)
    return redirect('home')
