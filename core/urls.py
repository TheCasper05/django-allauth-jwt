from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

urlpatterns = [
    path('admin/', admin.site.urls),

    # API endpoints con JWT
    path('api/auth/', include('dj_rest_auth.urls')),  # Login, logout, user details, password change/reset
    path('api/auth/registration/', include('dj_rest_auth.registration.urls')),  # Registro de usuarios
    path('api/auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),  # Refresh token
    path('api/auth/token/verify/', TokenVerifyView.as_view(), name='token_verify'),  # Verify token

    # Allauth social login (Google, Microsoft) - NECESARIO para social auth
    path('accounts/', include('allauth.urls')),

    # Allauth headless endpoints (API pura sin cookies)
    path('api/_allauth/', include('allauth.headless.urls')),

    # URLs tradicionales de tu app
    path("", include("auth_project.urls"))
]



