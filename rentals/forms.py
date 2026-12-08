from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from django.db import transaction

from .models import CustomerProfile
from .roles import CUSTOMER


class CustomerRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    phone = forms.CharField(max_length=20)
    license_number = forms.CharField(label="Driver's license number", max_length=30)
    address = forms.CharField(max_length=200, required=False)

    class Meta(UserCreationForm.Meta):
        fields = ("username", "first_name", "last_name")

    def clean_license_number(self):
        number = self.cleaned_data["license_number"].strip().upper()
        if CustomerProfile.objects.filter(license_number=number).exists():
            raise forms.ValidationError("This license number is already registered.")
        return number

    @transaction.atomic  # save everything, or nothing
    def save(self):
        user = super().save()
        group, _ = Group.objects.get_or_create(name=CUSTOMER)
        user.groups.add(group)
        CustomerProfile.objects.create(
            user=user,
            phone=self.cleaned_data["phone"],
            license_number=self.cleaned_data["license_number"],
            address=self.cleaned_data["address"],
        )
        return user
