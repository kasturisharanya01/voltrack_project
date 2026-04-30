from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserAppliance

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text='@gmail.com')

    class Meta:
        model = User
        fields = ['username', 'email']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = 'Max 150 characters.'


class UserApplianceForm(forms.ModelForm):
    class Meta:
        model = UserAppliance
        fields = ['category', 'custom_name', 'watts', 'usage_frequency']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select', 'id': 'appliance-category'}),
            'custom_name': forms.TextInput(attrs={'class': 'form-control', 'id': 'custom-name-input', 'placeholder': 'Enter appliance name...'}),
            'watts': forms.NumberInput(attrs={'class': 'form-control', 'id': 'appliance-watts'}),
            'usage_frequency': forms.Select(attrs={'class': 'form-select'}),
        }
