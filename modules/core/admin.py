from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from modules.core.models import Dropdown, Profile, Role, Tenant, User

admin.site.register([Tenant, Role, Dropdown, Profile])


@admin.register(User)
class CoreUserAdmin(UserAdmin):
    ordering = ["email"]
    list_display = ["email", "tenant", "is_staff"]
    fieldsets = (
        (None, {"fields": ("email", "password", "status")}),
        ("Person", {"fields": ("first_name", "middle_name", "last_name", "phone_number", "dob", "gender")}),
        ("Access", {"fields": ("tenant", "roles", "is_active", "is_staff", "is_superuser")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "password1", "password2", "status", "tenant")}),
    )
    filter_horizontal = ("roles",)
