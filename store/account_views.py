
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.views import PasswordResetView
from django.views.decorators.http import require_POST

from .forms import (
    PersianUserCreationForm,
    PersianPasswordResetForm,
)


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
    reset_view = PasswordResetView.as_view(
        form_class=PersianPasswordResetForm,
        template_name='store/password_reset.html',
        email_template_name='store/password_reset_email.html',
        subject_template_name='store/password_reset_subject.txt',
        success_url='/password-reset/done/',
    )

    return reset_view(request)


@require_POST
def user_logout(request):
    logout(request)
    return redirect('home')
