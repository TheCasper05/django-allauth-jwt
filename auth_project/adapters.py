from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.account.adapter import DefaultAccountAdapter
from allauth.exceptions import ImmediateHttpResponse
from django.shortcuts import redirect
from django.contrib import messages
from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model, logout

User = get_user_model()


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    """
    Adapter personalizado para manejar el registro con proveedores sociales (Google, etc.)
    """

    def pre_social_login(self, request, sociallogin):
        """
        Se ejecuta antes de que se complete el login social.
        Conecta la cuenta social si el email ya existe.
        """
        print(f"\n{'=' * 70}")
        print(f"DEBUG: pre_social_login llamado")
        print(f"{'=' * 70}")
        print(f"sociallogin.is_existing: {sociallogin.is_existing}")
        print(f"request.user.is_authenticated: {request.user.is_authenticated}")

        # Si la cuenta social ya existe, permitir login normal
        if sociallogin.is_existing:
            print(f"✅ Cuenta social ya existe, permitiendo login")
            print(f"{'=' * 70}\n")
            return

        # Si el usuario ya está autenticado en la sesión, permitir conectar
        if request.user.is_authenticated:
            print(f"✅ Usuario ya autenticado, permitiendo conectar")
            print(f"{'=' * 70}\n")
            return

        # Obtener el email del social login
        email = None
        if sociallogin.email_addresses:
            email = sociallogin.email_addresses[0].email

        print(f"Email del social login: {email}")

        if not email:
            print(f"❌ No hay email en sociallogin")
            print(f"{'=' * 70}\n")
            return

        # Verificar si existe un usuario con este email
        try:
            user = User.objects.get(email__iexact=email)
            print(f"✅ Usuario encontrado: {user.username} (ID: {user.id})")

            # Conectar la cuenta social con el usuario existente
            # Esto permite que allauth complete el login automáticamente
            sociallogin.connect(request, user)

            print(f"✅ sociallogin.connect() ejecutado")
            print(f"{'=' * 70}\n")

        except User.DoesNotExist:
            # El email no existe, permitir registro normal
            print(f"ℹ️  Usuario no existe, permitiendo registro nuevo")
            print(f"{'=' * 70}\n")
            pass

    def is_auto_signup_allowed(self, request, sociallogin):
        """
        Determina si se permite el registro automático con social login.
        Ahora permite signup siempre, ya que pre_social_login maneja la conexión
        de cuentas existentes.
        """
        return super().is_auto_signup_allowed(request, sociallogin)

    def save_user(self, request, sociallogin, form=None):
        """
        Guardar el usuario y extraer información básica de Google.
        Guarda la información en la sesión para usarla en el formulario de completar perfil.
        """
        user = super().save_user(request, sociallogin, form)

        # Extraer datos básicos de Google
        extra_data = sociallogin.account.extra_data

        # Datos básicos de perfil (siempre disponibles con scope 'profile')
        google_data = {
            'first_name': extra_data.get('given_name', ''),
            'last_name': extra_data.get('family_name', ''),
            'photo': extra_data.get('picture', ''),
        }

        # Guardar en la sesión
        request.session['google_profile_data'] = google_data

        return user

    def get_login_redirect_url(self, request):
        """
        Redirigir después del login social.
        Siempre redirige al callback para convertir la sesión de Django en tokens JWT.
        """
        print(f"\n{'=' * 70}")
        print("DEBUG: CustomSocialAccountAdapter.get_login_redirect_url llamado")
        print(f"{'=' * 70}")
        print("→ Redirigiendo a: /auth/social/callback/")
        print(f"{'=' * 70}\n")
        return '/auth/social/callback/'


class CustomAccountAdapter(DefaultAccountAdapter):
    """
    Adapter personalizado para el sistema de cuentas regular
    """

    def is_open_for_signup(self, request):
        """
        Determina si el registro está abierto
        """
        return True

    def get_login_redirect_url(self, request):
        """
        Redirigir al usuario después del login basándose en su estado de onboarding.
        Para login social, siempre redirigir al callback para obtener tokens JWT.
        """
        user = request.user

        # Detectar si es un login social (Google, Microsoft, etc.)
        # Esto se puede detectar verificando si hay una socialaccount en el request
        # o si viene del flujo de allauth social
        is_social_login = request.path.startswith('/accounts/google/') or \
                         request.path.startswith('/accounts/microsoft/') or \
                         'socialaccount' in request.session.get('allauth', {})

        if is_social_login:
            print(f"→ Login social detectado, redirigiendo a callback para obtener JWT")
            print(f"{'=' * 70}\n")
            return '/auth/social/callback/'

        # Para login normal (email/password), redirigir según onboarding
        if not user.onboarding_completed:
            print(f"→ Redirigiendo a: /complete-profile/")
            print(f"{'=' * 70}\n")
            return '/complete-profile/'

        # Si ya completó el onboarding, ir al home
        print(f"→ Redirigiendo a: /")
        print(f"{'=' * 70}\n")
        return '/'

    def get_email_verification_redirect_url(self, email_address):
        """
        Redirigir al usuario después de verificar el email.
        Se redirige a login para que inicie sesión y luego complete su perfil.
        """
        return '/accounts/login/'
