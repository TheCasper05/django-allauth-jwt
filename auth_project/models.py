from django.db import models
from django.contrib.auth.models import AbstractUser
from . import enums 
from django.utils.translation import gettext_lazy as _
import uuid






 # Perfil Del Usuario (Crear luego de Registro)
class User(AbstractUser):
    """
    Custom User model with UUID as primary key.
    Extends Django's AbstractUser to add UUID primary key.
    This model is designed to work with django-allauth for authentication.
    """

    id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False, verbose_name=_("User ID")
    )
    onboarding_completed = models.BooleanField(
        default=False,
        verbose_name=_("Onboarding Completed"),
        help_text=_("Indicates whether the user has completed the onboarding process"),
    )


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    primary_role = models.CharField(
        max_length=20, choices=enums.PrimaryRole.choices, verbose_name=_("Primary Role")
    )

    # Profile data
    phone = models.CharField(
        max_length=20, blank=True, null=True, verbose_name=_("Phone")
    )
    photo = models.TextField(blank=True, null=True, verbose_name=_("Photo URL"))
    bio = models.TextField(blank=True, null=True, verbose_name=_("Bio"))
    timezone = models.CharField(
        max_length=50, default="UTC", verbose_name=_("Timezone")
    )
    language_preference = models.CharField(
        max_length=10, default="en", verbose_name=_("Language Preference")
    )
    first_name = models.CharField(max_length=30, verbose_name=_("First Name"))
    last_name = models.CharField(max_length=30, verbose_name=_("Last Name"))
    birthday = models.DateField(blank=True, null=True, verbose_name=_("Birthday"))
    country = models.CharField(
        max_length=2,
        blank=True,
        null=True,
        help_text=_("ISO 3166-1 alpha-2 country code (2 uppercase letters)"),
        verbose_name=_("Country"),
    )

    # Document info (optional)
    document_type = models.CharField(
        max_length=20,
        choices=enums.DocumentType.choices,
        blank=True,
        null=True,
        verbose_name=_("Document Type"),
    )
    document_number = models.CharField(
        max_length=50, blank=True, null=True, verbose_name=_("Document Number")
    )
    document_type_other = models.TextField(
        blank=True,
        null=True,
        help_text=_("Only used if document_type is OTHER"),
        verbose_name=_("Document Type Other"),
    )
    def __str__(self):
        return f"{self.user.username} - {self.get_primary_role_display()}"