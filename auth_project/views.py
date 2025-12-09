from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserProfile
from .serializers import UserProfileSerializer, UserSerializer


def index(request):
    """Vista principal"""
    return render(request, "index.html")


def login_view(request):
    """Vista de login con JWT"""
    return render(request, "auth/login.html")


def register_view(request):
    """Vista de registro con JWT"""
    return render(request, "auth/register.html")


def complete_profile_view(request):
    """Vista para completar perfil con JWT"""
    from django.shortcuts import redirect

    # DEBUG: Verificar si el usuario está autenticado
    print(f"\n{'=' * 70}")
    print(f"DEBUG: complete_profile_view (TEMPLATE) llamado")
    print(f"{'=' * 70}")
    print(f"request.user: {request.user}")
    print(f"request.user.is_authenticated: {request.user.is_authenticated}")
    print(f"request.session.session_key: {request.session.session_key}")
    print(f"Cookies en request: {list(request.COOKIES.keys())}")
    print(f"{'=' * 70}\n")

    # Si no está autenticado, redirigir al login
    if not request.user.is_authenticated:
        print(f"⚠️ Usuario no autenticado en vista, redirigiendo a login")
        return redirect('/login/')

    return render(request, "auth/complete_profile.html")


def social_callback_view(request):
    """Vista de callback para social login (Google/Microsoft)"""
    return render(request, "auth/social_callback.html")


def debug_tokens_view(request):
    """Vista de debug para ver tokens JWT"""
    return render(request, "debug_tokens.html")


@api_view(['POST'])
@permission_classes([AllowAny])
def debug_jwt_token(request):
    """
    Endpoint de debug para verificar si un token JWT es válido
    """
    import jwt
    from django.conf import settings
    from rest_framework_simplejwt.authentication import JWTAuthentication

    token = request.data.get('token', '')

    if not token:
        return Response({
            'error': 'No se proporcionó un token'
        }, status=status.HTTP_400_BAD_REQUEST)

    result = {
        'token_received': token[:50] + '...',
        'token_length': len(token)
    }

    # 1. Decodificar el token
    try:
        decoded = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=['HS256']
        )
        result['decoded_payload'] = decoded
        result['user_id_in_token'] = decoded.get('user_id')
        result['user_id_type'] = str(type(decoded.get('user_id')).__name__)
    except Exception as e:
        result['decode_error'] = str(e)
        return Response(result, status=status.HTTP_400_BAD_REQUEST)

    # 2. Intentar validar con JWTAuthentication
    try:
        jwt_auth = JWTAuthentication()
        validated_token = jwt_auth.get_validated_token(token)
        result['token_validated'] = True

        # 3. Intentar obtener el usuario
        try:
            user = jwt_auth.get_user(validated_token)
            result['user_found'] = True
            result['user_info'] = {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
                'is_authenticated': user.is_authenticated
            }
        except Exception as e:
            result['user_found'] = False
            result['user_error'] = str(e)
            result['user_error_type'] = type(e).__name__

    except Exception as e:
        result['token_validated'] = False
        result['validation_error'] = str(e)
        result['validation_error_type'] = type(e).__name__

    return Response(result, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def complete_profile_api(request):
    """
    API endpoint para completar el perfil del usuario.
    GET: Obtiene información del perfil actual (si existe)
    POST: Crea o actualiza el perfil del usuario
    """
    # DEBUG: Log para ver qué está pasando
    print(f"\n{'=' * 70}")
    print(f"DEBUG: complete_profile_api llamado")
    print(f"{'=' * 70}")
    print(f"request.user: {request.user}")
    print(f"request.user.is_authenticated: {request.user.is_authenticated}")
    print(f"request.auth: {request.auth}")
    print(f"Authorization header: {request.META.get('HTTP_AUTHORIZATION', 'NO HEADER')}")
    print(f"{'=' * 70}\n")

    user = request.user

    if request.method == 'GET':
        # Verificar si ya tiene perfil
        try:
            profile = user.profile
            serializer = UserProfileSerializer(profile)
            return Response({
                'has_profile': True,
                'profile': serializer.data,
                'onboarding_completed': user.onboarding_completed
            })
        except UserProfile.DoesNotExist:
            return Response({
                'has_profile': False,
                'onboarding_completed': user.onboarding_completed
            })

    elif request.method == 'POST':
        # Verificar si ya completó el onboarding
        if user.onboarding_completed:
            return Response(
                {'detail': 'Ya has completado tu perfil.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Obtener o crear perfil
        try:
            profile = user.profile
            serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        except UserProfile.DoesNotExist:
            serializer = UserProfileSerializer(data=request.data)

        if serializer.is_valid():
            profile = serializer.save(user=user)

            # Marcar onboarding como completado
            user.onboarding_completed = True
            user.save()

            # Retornar información actualizada del usuario
            user_serializer = UserSerializer(user)

            return Response({
                'message': '¡Perfil completado exitosamente!',
                'user': user_serializer.data
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def get_tokens_from_session(request):
    """
    Endpoint para obtener tokens JWT cuando el usuario tiene una sesión de navegador activa.
    Útil después del login social con allauth.

    IMPORTANTE: Este endpoint usa SessionAuthentication manualmente porque
    DRF está configurado para usar solo JWT por defecto.
    """
    # Forzar autenticación desde la sesión de Django
    from django.contrib.auth import get_user
    from django.contrib.auth.models import AnonymousUser as DjangoAnonymousUser

    # Obtener el usuario de la sesión directamente
    if hasattr(request, '_cached_user'):
        del request._cached_user

    django_user = get_user(request)

    print(f"🔍 Usuario desde get_user(): {django_user}")
    print(f"🔍 ¿Es AnonymousUser?: {isinstance(django_user, DjangoAnonymousUser)}")

    if django_user and django_user.is_authenticated:
        request.user = django_user
        print(f"✅ Usuario autenticado desde sesión Django: {request.user}")

    # DEBUG
    print(f"\n{'=' * 70}")
    print(f"DEBUG: get_tokens_from_session llamado")
    print(f"{'=' * 70}")
    print(f"request.user: {request.user}")
    print(f"request.user.is_authenticated: {request.user.is_authenticated}")
    print(f"request.session.session_key: {request.session.session_key}")
    print(f"Cookies en request: {list(request.COOKIES.keys())}")
    print(f"HTTP_COOKIE header: {request.META.get('HTTP_COOKIE', 'NO COOKIE HEADER')[:100]}")

    # Verificar si el usuario está autenticado con sesión de Django
    if not request.user.is_authenticated:
        print(f"❌ Usuario NO autenticado")
        print(f"{'=' * 70}\n")
        return Response(
            {
                'detail': 'Usuario no autenticado. Debes hacer login primero.',
                'code': 'not_authenticated'
            },
            status=status.HTTP_401_UNAUTHORIZED
        )

    # Generar tokens JWT para el usuario
    user = request.user
    print(f"✅ Generando tokens para: {user.username} (ID: {user.id})")

    refresh = RefreshToken.for_user(user)
    access_token_str = str(refresh.access_token)

    print(f"✅ Token generado (primeros 50 chars): {access_token_str[:50]}...")
    print(f"{'=' * 70}\n")

    # Serializar datos del usuario
    user_serializer = UserSerializer(user)

    return Response({
        'access': access_token_str,
        'refresh': str(refresh),
        'user': user_serializer.data
    }, status=status.HTTP_200_OK)
