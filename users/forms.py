from django import forms
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError

from team_finder.validators import validate_github_url

from .models import User


class RegistrationForm(forms.ModelForm):
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput,
        min_length=8,
    )

    class Meta:
        model = User
        fields = ("name", "surname", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                "Пользователь с таким адресом уже зарегистрирован.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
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
    class Meta:
        model = User
        fields = ("name", "surname", "avatar", "about",
                  "email", "phone", "github_url")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].required = True

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip().replace(" ", "")
        if phone.startswith("8"):
            phone = "+7" + phone[1:]
        if len(phone) != 12 or not phone.startswith("+7") or not phone[2:].isdigit():
            raise ValidationError(
                "Введите номер в формате 8XXXXXXXXXX или +7XXXXXXXXXX.")
        existing = User.objects.filter(
            phone=phone).exclude(id=self.instance.id)
        if existing.exists():
            raise ValidationError("Этот номер телефона уже используется.")
        return phone

    def clean_github_url(self):
        return validate_github_url(self.cleaned_data.get("github_url", ""))
