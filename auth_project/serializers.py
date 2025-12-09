from rest_framework import serializers
from dj_rest_auth.serializers import UserDetailsSerializer as DefaultUserDetailsSerializer
from dj_rest_auth.registration.serializers import RegisterSerializer as DefaultRegisterSerializer
from .models import UserProfile, User
from . import enums
from datetime import date
import re


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer para el perfil del usuario"""

    class Meta:
        model = UserProfile
        fields = [
            'primary_role',
            'first_name',
            'last_name',
            'phone',
            'birthday',
            'country',
            'document_type',
            'document_number',
            'document_type_other',
            'bio',
            'photo',
            'timezone',
            'language_preference',
        ]
        read_only_fields = ['photo', 'timezone', 'language_preference']

    def validate_country(self, value):
        """Validar que el código de país sea de 2 letras mayúsculas."""
        if value:
            value = value.upper()
            if len(value) != 2:
                raise serializers.ValidationError('El código de país debe ser de 2 letras (ej: CO, US, MX)')
        return value

    def validate_birthday(self, value):
        """Validar fecha de nacimiento"""
        if value is None:
            return value

        MIN_AGE = 16
        MAX_BIRTHDAY_YEAR = 1925
        today = date.today()

        if value > today:
            raise serializers.ValidationError('No puede ingresar una fecha de nacimiento mayor a la actual.')

        age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))

        if age < MIN_AGE:
            raise serializers.ValidationError(f"Debes tener al menos {MIN_AGE} años de edad.")

        if value.year < MAX_BIRTHDAY_YEAR:
            raise serializers.ValidationError("La fecha de nacimiento es demasiado antigua.")

        return value

    def validate_phone(self, value):
        """Validar teléfono"""
        if not value:
            return value

        pattern = r'^\+?\d[\d ]+$'
        if not re.match(pattern, value):
            raise serializers.ValidationError("El teléfono solo puede contener un '+' al inicio y luego números.")

        if len(value) < 8:
            raise serializers.ValidationError("Número de teléfono muy corto")

        return value

    def validate_document_number(self, value):
        """Validar número de documento"""
        if not value:
            return value

        if not str(value).isdigit():
            raise serializers.ValidationError("El número de identificación debe contener solo dígitos.")

        return value

    def validate(self, data):
        """Validaciones cruzadas"""
        document_type = data.get('document_type')
        document_type_other = data.get('document_type_other')

        # Si el tipo de documento es OTHER, debe especificar cuál
        if document_type == enums.DocumentType.OTHER and not document_type_other:
            raise serializers.ValidationError({
                'document_type_other': 'Debes especificar el tipo de documento cuando seleccionas "Otro"'
            })

        return data


class UserSerializer(serializers.ModelSerializer):
    """Serializer para el usuario con información de perfil"""
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'onboarding_completed', 'profile']
        read_only_fields = ['id', 'email', 'username', 'onboarding_completed']


class CustomUserDetailsSerializer(DefaultUserDetailsSerializer):
    """
    Serializer personalizado para los detalles del usuario en dj-rest-auth.
    Incluye el campo onboarding_completed.
    """
    onboarding_completed = serializers.BooleanField(read_only=True)

    class Meta(DefaultUserDetailsSerializer.Meta):
        fields = DefaultUserDetailsSerializer.Meta.fields + ('onboarding_completed',)
        read_only_fields = DefaultUserDetailsSerializer.Meta.read_only_fields + ('onboarding_completed',)


class CustomRegisterSerializer(DefaultRegisterSerializer):
    """
    Serializer personalizado para el registro.
    No requiere username, solo email y contraseñas.
    """
    username = None  # Eliminar el campo username

    def get_cleaned_data(self):
        """Sobrescribir para no incluir username"""
        return {
            'email': self.validated_data.get('email', ''),
            'password1': self.validated_data.get('password1', ''),
        }

    def save(self, request):
        """Sobrescribir para crear usuario sin username"""
        from allauth.account.models import EmailAddress

        email = self.validated_data.get('email')
        password = self.validated_data.get('password1')

        # Crear usuario con email como username
        user = User.objects.create_user(
            username=email,  # Usar email como username
            email=email,
            password=password
        )

        # Crear EmailAddress para allauth
        EmailAddress.objects.create(
            user=user,
            email=email,
            primary=True,
            verified=False  # Se verificará después si es necesario
        )

        return user
