from django import forms
from .models import UserProfile
from . import enums
from datetime import date
from django.core.exceptions import ValidationError
import re

class CompleteProfileForm(forms.ModelForm):
    """
    Formulario para completar el perfil del usuario después del registro y verificación de email.
    """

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
        ]
        widgets = {
            'primary_role': forms.Select(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+573001234567'}),
            'birthday': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'CO (código ISO)', 'maxlength': '2'}),
            'document_type': forms.Select(attrs={'class': 'form-control'}),
            'document_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Número de documento'}),
            'document_type_other': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Especifica el tipo de documento'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Cuéntanos sobre ti'}),
        }

    def clean_country(self):
        """Validar que el código de país sea de 2 letras mayúsculas."""
        country = self.cleaned_data.get('country', '').upper()
        if country and len(country) != 2:
            raise forms.ValidationError('El código de país debe ser de 2 letras (ej: CO, US, MX)')
        return country

    def clean(self):
        """Validaciones adicionales."""
        cleaned_data = super().clean()
        document_type = cleaned_data.get('document_type')
        document_type_other = cleaned_data.get('document_type_other')

        # Si el tipo de documento es OTHER, debe especificar cuál
        if document_type == enums.DocumentType.OTHER and not document_type_other:
            raise forms.ValidationError({
                'document_type_other': 'Debes especificar el tipo de documento cuando seleccionas "Otro"'
            })

        return cleaned_data

    def clean_birthday(self):
        birthday = self.cleaned_data.get("birthday")
        MIN_AGE = 16
        MAX_BIRTHDAY_YEAR = 1925
        if birthday is None: 
            return #No se ingresó fecha
        
        today = date.today()
        
        if birthday > today: # Fecha de nacimiento futura
            raise forms.ValidationError('No puede ingresar una fecha de nacimiento mayor a la actual.')
        
        age = today.year - birthday.year - (
            (today.month, today.day) <  (birthday.month, birthday.day)
        )
        
        if age < MIN_AGE: # edades muy menores
            raise ValidationError("Debes tener al menos 1 año de edad.")
        
        if birthday.year < MAX_BIRTHDAY_YEAR: # Edades muy mayores (125 años)
            raise ValidationError("La fecha de nacimiento es demasiado antigua.")

        return birthday
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        
        if not phone:
            return # No se ingresó telefono 
        
        pattern = r'^\+?\d[\d ]+$'
        if not re.match(pattern, phone):
            raise ValidationError("El teléfono solo puede contener un '+' al inicio y luego números.")
        
        if len(phone) < 8:
            raise ValidationError("Número de telefono muy corto")
       
        return phone
    
    def clean_document_number(self):
       doc = self.cleaned_data.get('document_number')

       if not doc:
            return doc

       if not str(doc).isdigit():
            raise ValidationError("El número de identificación debe contener solo dígitos.")

       return doc