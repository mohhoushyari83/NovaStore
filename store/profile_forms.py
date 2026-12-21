
from django import forms
from django.contrib.auth import get_user_model

from .models import Profile


User = get_user_model()


class ProfileUpdateForm(forms.ModelForm):

    first_name = forms.CharField(
        label='نام',
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'نام خود را وارد کنید',
            'class': 'form-input',
        })
    )

    last_name = forms.CharField(
        label='نام خانوادگی',
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'نام خانوادگی خود را وارد کنید',
            'class': 'form-input',
        })
    )

    email = forms.EmailField(
        label='آدرس ایمیل',
        required=False,
        widget=forms.EmailInput(attrs={
            'placeholder': 'example@email.com',
            'class': 'form-input',
            'dir': 'ltr',
        })
    )

    profile_image = forms.ImageField(
        label='عکس پروفایل',
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-input',
            'accept': 'image/*',
            'id': 'profileImageInput',
        })
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.profile_instance = Profile.objects.get_or_create(
            user=self.instance
        )[0]
