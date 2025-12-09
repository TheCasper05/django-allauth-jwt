from django import forms 
from django.utils.translation import gettext_lazy as _
from auth_project.models import UserProfile

class CustomSignupForm(forms.Form):
    first_name = forms.CharField(
        max_length=30, 
        verbose_name=_("First Name"),
        widget=forms.TextInput(attrs={'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=30, 
        verbose_name=_("Last Name"),
        widget=forms.TextInput(attrs={'placeholder': 'Last Name'})
    )
    
    phone = forms.CharField(
        max_length=20, 
        blank=True, null=True, 
        verbose_name=_("Phone"),
        widget=forms.TextInput(attrs={'placeholder': 'Phone'})
    )
    def signup(self, request, user):
        """Se llama antes de crear el usuario y guardarlo en la base de datos
           lo que permite guardar la información completa en la db  """
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        user.save()
        
        profile = UserProfile(user=user)
        profile.phone = self.cleaned_data.get('phone', '')
        profile.save()