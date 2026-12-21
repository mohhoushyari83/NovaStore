
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Profile
from .profile_forms import ProfileUpdateForm


@login_required(login_url='login')
def profile(request):
    profile_instance, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if form.is_valid():
            form.save()

            new_image = form.cleaned_data.get('profile_image')

            if new_image:
                profile_instance.image = new_image
                profile_instance.save()

            messages.success(
                request,
                'اطلاعات پروفایل شما با موفقیت به‌روزرسانی شد.'
            )
            return redirect('profile')

    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(request, 'store/profile.html', {
        'profile_user': request.user,
        'form': form,
        'profile': profile_instance,
    })
