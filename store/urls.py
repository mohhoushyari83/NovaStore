
from django.urls import path
from django.contrib.auth import views as auth_views

from . import views, cart_views, account_views, profile_views, favorite_views


urlpatterns = [
    path('', views.home, name='home'),

    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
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

    path(
        'cart/add/<int:product_id>/',
        cart_views.cart_add,
        name='cart_add'
    ),

    path(
        'cart/remove/<int:product_id>/',
        cart_views.cart_remove,
        name='cart_remove'
    ),
]
