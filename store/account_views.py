from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.views.decorators.http import require_POST

from .forms import PersianUserCreationForm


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


@require_POST
def user_logout(request):
    logout(request)
    return redirect('home')