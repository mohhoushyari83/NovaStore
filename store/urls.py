
from django.urls import path
from django.contrib.auth import views as auth_views

from . import (
    views,
    cart_views,
    account_views,
    profile_views,
    favorite_views,
    order_views,
)


urlpatterns = [
    path('', views.home, name='home'),

    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),
    path(
        'product/<int:product_id>/review/',
        views.add_review,
        name='add_review'
    ),

    path('signup/', account_views.signup, name='signup'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='store/login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),

    path('logout/', account_views.user_logout, name='logout'),
    path('profile/', profile_views.profile, name='profile'),

    path('favorites/', favorite_views.favorite_list, name='favorite_list'),
    path(
        'favorites/toggle/<int:product_id>/',
        favorite_views.favorite_toggle,
        name='favorite_toggle'
    ),

    path('cart/', cart_views.cart_detail, name='cart_detail'),
    path('cart/add/<int:product_id>/', cart_views.cart_add, name='cart_add'),
    path(
        'cart/remove/<int:product_id>/',
        cart_views.cart_remove,
        name='cart_remove'
    ),

    path(
        'cart/apply-discount/',
        cart_views.apply_discount_code,
        name='apply_discount_code'
    ),
    path(
        'cart/remove-discount/',
        cart_views.remove_discount_code,
        name='remove_discount_code'
    ),

    # تسویه حساب
    path(
        'checkout/',
        order_views.checkout,
        name='checkout'
    ),

    # نتیجه ثبت سفارش
    path(
        'order/success/<str:order_number>/',
        order_views.order_success,
        name='order_success'
    ),

    # دانلود فاکتور PDF
    path(
        'order/pdf/<str:order_number>/',
        order_views.download_order_pdf,
        name='order_pdf'
    ),
]
