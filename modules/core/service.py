from django.core.exceptions import PermissionDenied


class ServiceError(Exception):
    """A business-rule failure whose message is safe to show the user."""


def require_role(user, *roles: str) -> None:
    if user.is_superuser or user.roles.filter(name__in=roles).exists():
        return
    raise PermissionDenied
