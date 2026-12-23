"""Кастомные права."""
from rest_framework.permissions import BasePermission


class IsAuthorOrAdmin(BasePermission):
    """Изменять может только автор или админ."""

    def has_object_permission(self, request, view, obj):
        """Проверка прав на объект."""
        return request.user.is_staff or request.user == obj
