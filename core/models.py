import random
from io import BytesIO
from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

class UserManager(BaseUserManager):
    use_in_migrations = True
    def create_user(self, email, name, surname, password=None, **extra_fields):
        if not email:
            raise ValueError("Email обязателен")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, surname=surname, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    def create_superuser(self, email, name, surname, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        if not extra_fields["is_staff"] or not extra_fields["is_superuser"]:
            raise ValueError("Суперпользователь должен иметь is_staff=True и is_superuser=True")
        return self.create_user(email, name, surname, password, **extra_fields)

class Skill(models.Model):
    name = models.CharField(max_length=124, unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    class Meta:
        ordering = ["name"]
    def __str__(self):
        return self.name

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=124)
    surname = models.CharField(max_length=124)
    avatar = models.ImageField(upload_to="avatars/", blank=True)
    phone = models.CharField(max_length=12, blank=True)
    github_url = models.URLField(blank=True)
    about = models.CharField(max_length=256, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    skills = models.ManyToManyField(Skill, blank=True, related_name="users")
    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]
    class Meta:
        ordering = ["-date_joined", "-id"]
    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"
    def save(self, *args, **kwargs):
        creating = self.pk is None
        super().save(*args, **kwargs)
        if creating and not self.avatar:
            self.avatar.save(f"user-{self.pk}.png", self._make_avatar(), save=True)
    def _make_avatar(self):
        palette = ["#dceafe", "#e7f4e4", "#fce8d5", "#eee4fa", "#f8e1e7", "#e2f0ef"]
        image = Image.new("RGB", (256, 256), random.choice(palette))
        draw = ImageDraw.Draw(image)
        letter = (self.name or "?")[0].upper()
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 120)
        except OSError:
            font = ImageFont.load_default()
        box = draw.textbbox((0, 0), letter, font=font)
        draw.text(((256 - (box[2]-box[0]))/2, (256 - (box[3]-box[1]))/2 - box[1]),
                  letter, fill="#344054", font=font)
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        return ContentFile(buffer.getvalue())

class Project(models.Model):
    STATUS_CHOICES = [("open", "Открыт"), ("closed", "Закрыт")]
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_projects")
    created_at = models.DateTimeField(auto_now_add=True)
    github_url = models.URLField(blank=True)
    status = models.CharField(max_length=6, choices=STATUS_CHOICES, default="open")
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name="participated_projects")
    skills = models.ManyToManyField(Skill, blank=True, related_name="projects")
    class Meta:
        ordering = ["-created_at", "-id"]
    def __str__(self):
        return self.name
