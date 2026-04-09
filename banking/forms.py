from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Transaction, Request

class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)
    
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username', 'email', 'phone', 'address')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'Customer' # Default to Customer
        if commit:
            user.save()
        return user

class StaffCreationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
        
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'Staff'
        if commit:
            user.save()
        return user

class BalanceEditForm(forms.Form):
    new_balance = forms.DecimalField(max_digits=15, decimal_places=2, label="New Balance")
    reason = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), label="Reason for Change", required=True)

class TransferForm(forms.ModelForm):
    receiver_account_number = forms.CharField(max_length=20, label="Receiver Account Number")

    class Meta:
        model = Transaction
        fields = ['amount']

class SupportRequestForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ['request_type', 'description']
