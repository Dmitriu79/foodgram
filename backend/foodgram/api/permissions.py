"""Настройка прав."""
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAuthorOrAdmin(BasePermission):
    """Изменять объект может только автор или админ."""

    def has_object_permission(self, request, view, obj):
        """Проверка прав на объект."""
        return (
            request.method in SAFE_METHODS
            or request.user.is_staff
            or request.user == obj.author
        )
