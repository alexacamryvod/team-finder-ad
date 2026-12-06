from urllib.parse import urlparse

from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import PasswordChangeForm
from django.core.exceptions import ValidationError

from .models import User


class RegistrationForm(forms.ModelForm):
    name = forms.CharField(label="Имя", max_length=124)
    surname = forms.CharField(label="Фамилия", max_length=124)
    password = forms.CharField(
        label="Пароль", widget=forms.PasswordInput, min_length=8
    )

    class Meta:
        model = User
        fields = ("email",)
        labels = {
            "email": "Электронная почта",
        }
        widgets = {"email": forms.EmailInput(attrs={"autocomplete": "email"})}

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Пользователь с таким адресом уже зарегистрирован.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.name = self.cleaned_data["name"].strip()
        user.surname = self.cleaned_data["surname"].strip()
        user.email = self.cleaned_data["email"]
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class EmailLoginForm(forms.Form):
    email = forms.EmailField(label="Электронная почта")
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        data = super().clean()
        if data.get("email") and data.get("password"):
            self.user = authenticate(
                self.request,
                username=data["email"].strip().lower(),
                password=data["password"],
            )
            if self.user is None:
                raise forms.ValidationError("Неверная почта или пароль.")
        return data


class ProfileForm(forms.ModelForm):
    name = forms.CharField(label="Имя", max_length=124)
    surname = forms.CharField(label="Фамилия", max_length=124)

    class Meta:
        model = User
        fields = ("avatar", "about", "email", "phone", "github_url")
        labels = {
            "avatar": "Аватар",
            "about": "О себе",
            "email": "Электронная почта",
            "phone": "Телефон",
            "github_url": "GitHub",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].required = True
        if self.instance and self.instance.pk:
            self.fields["name"].initial = self.instance.name
            self.fields["surname"].initial = self.instance.surname

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip().replace(" ", "")
        if phone.startswith("8"):
            phone = "+7" + phone[1:]
        if len(phone) != 12 or not phone.startswith("+7") or not phone[2:].isdigit():
            raise ValidationError("Введите номер в формате 8XXXXXXXXXX или +7XXXXXXXXXX.")
        normalized = phone
        existing = User.objects.filter(phone=normalized).exclude(pk=self.instance.pk)
        if existing.exists():
            raise ValidationError("Этот номер телефона уже используется.")
        return normalized

    def clean_github_url(self):
        value = self.cleaned_data.get("github_url", "").strip()
        if value and urlparse(value).hostname not in {"github.com", "www.github.com"}:
            raise ValidationError("Укажите ссылку на github.com.")
        return value

    def save(self, commit=True):
        user = super().save(commit=False)
        user.name = self.cleaned_data["name"].strip()
        user.surname = self.cleaned_data["surname"].strip()
        if commit:
            user.save()
        return user


class UserPasswordChangeForm(PasswordChangeForm):
    pass
