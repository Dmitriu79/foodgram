"""Настройка прав."""
from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAuthorOrAdminOrReadOnly(BasePermission):
    """Изменять рецепт может только автор или админ."""

    def has_permission(self, request, view):
        """Проверка доступа к эндпоинту."""
        return (
            request.method in SAFE_METHODS
            or request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):
        """Проверка прав на объект."""
        if (
            request.method in SAFE_METHODS
            or request.user.is_staff
            or request.user == obj.author
        ):
            return True
        return False
