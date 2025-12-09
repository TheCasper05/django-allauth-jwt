from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name='home'),
    path("login/", views.login_view, name='login'),
    path("register/", views.register_view, name='register'),
    path("complete-profile/", views.complete_profile_view, name='complete_profile'),
    path("api/complete-profile/", views.complete_profile_api, name='complete_profile_api'),
    path("api/get-tokens/", views.get_tokens_from_session, name='get_tokens_from_session'),
    path("api/debug-jwt/", views.debug_jwt_token, name='debug_jwt_token'),
    path("auth/social/callback/", views.social_callback_view, name='social_callback'),
    path("debug/tokens/", views.debug_tokens_view, name='debug_tokens'),
]
