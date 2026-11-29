from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from modules.core.choices import StatusChoices
from modules.core.models.base import BaseModel, Dropdown
from modules.core.models.tenant import Tenant


class Role(BaseModel):
    """admin / coe / hod / faculty / student - rows, so new roles need no deploy."""

    name = models.CharField(max_length=30, unique=True)

    def __str__(self) -> str:
        return self.name


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email is required")
        extra.setdefault("status", StatusChoices.CREATED)
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        return self.create_user(email, password, **extra)


class User(AbstractUser, BaseModel):
    username = None
    email = models.EmailField(unique=True)
    tenant = models.ForeignKey(
        Tenant, on_delete=models.PROTECT, null=True, blank=True, related_name="users"
    )  # null only for platform superusers
    middle_name = models.CharField(max_length=30, blank=True)
    phone_number = models.CharField(max_length=10, blank=True)
    dob = models.DateField(null=True, blank=True)
    gender = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    roles = models.ManyToManyField(Role, blank=True, related_name="users")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self) -> str:
        return self.email


class Profile(BaseModel):
    """A student's place in the college tree; exams are matched against it."""

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    course = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    department = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    year = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    section = models.ForeignKey(
        Dropdown, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
