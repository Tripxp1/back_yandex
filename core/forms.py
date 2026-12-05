import re
from django import forms
from django.contrib.auth import authenticate, password_validation
from django.core.exceptions import ValidationError
from django.db.models import Q
from .models import User, Project

def validate_github(value):
    if value and not re.match(r"^https?://(www\.)?github\.com(/|$)", value, re.I):
        raise ValidationError("Укажите корректную ссылку на github.com.")

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль")
    class Meta:
        model = User
        fields = ["name", "surname", "email", "password"]
    def clean_email(self):
        return self.cleaned_data["email"].lower()
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit: user.save()
        return user

class LoginForm(forms.Form):
    email = forms.EmailField(label="Email")
    password = forms.CharField(widget=forms.PasswordInput, label="Пароль")
    def __init__(self, *args, **kwargs):
        self.user = None
        super().__init__(*args, **kwargs)
    def clean(self):
        data = super().clean()
        if data.get("email") and data.get("password"):
            self.user = authenticate(username=data["email"], password=data["password"])
            if self.user is None:
                raise ValidationError("Неверный email или пароль.")
        return data

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["name", "surname", "avatar", "about", "phone", "github_url"]
        widgets = {"about": forms.Textarea(attrs={"rows": 4})}
    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()
        if not phone:
            return phone
        if not re.fullmatch(r"(?:8\d{10}|\+7\d{10})", phone):
            raise ValidationError("Введите номер в формате 8XXXXXXXXXX или +7XXXXXXXXXX.")
        normalized = "+7" + phone[1:] if phone.startswith("8") else phone
        qs = User.objects.exclude(pk=self.instance.pk).filter(phone__in=[phone, normalized])
        if phone.startswith("8"):
            qs = User.objects.exclude(pk=self.instance.pk).filter(
                Q(phone=phone) | Q(phone=normalized) | Q(phone="8" + normalized[2:])
            )
        if qs.exists():
            raise ValidationError("Этот номер уже используется другим пользователем.")
        return normalized
    def clean_github_url(self):
        value = self.cleaned_data.get("github_url", "")
        validate_github(value)
        return value

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ["name", "description", "github_url", "status"]
        widgets = {"description": forms.Textarea(attrs={"rows": 6})}
    def clean_github_url(self):
        value = self.cleaned_data.get("github_url", "")
        validate_github(value)
        return value

class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(widget=forms.PasswordInput, label="Старый пароль")
    new_password1 = forms.CharField(widget=forms.PasswordInput, label="Новый пароль")
    new_password2 = forms.CharField(widget=forms.PasswordInput, label="Повторите пароль")
    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
    def clean_old_password(self):
        value = self.cleaned_data["old_password"]
        if not self.user.check_password(value):
            raise ValidationError("Старый пароль указан неверно.")
        return value
    def clean(self):
        data = super().clean()
        if data.get("new_password1") and data.get("new_password2"):
            if data["new_password1"] != data["new_password2"]:
                self.add_error("new_password2", "Пароли не совпадают.")
            else:
                password_validation.validate_password(data["new_password1"], self.user)
        return data
