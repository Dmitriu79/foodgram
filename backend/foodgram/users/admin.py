"""Настройка админ зоны."""
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Follow

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Отображение пользователей в админке."""

    list_display = (
        'id', 'username', 'email', 'first_name', 'last_name', 'is_staff'
    )

    search_fields = ('username', 'email', 'first_name', 'last_name')

    ordering = ('id',)

    fieldsets = tuple(BaseUserAdmin.fieldsets or ()) + (
        ('Дополнительно', {'fields': ('avatar',)}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'first_name', 'last_name',
                'password1', 'password2',
            ),
        }),
    )


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    """Отображение подписок."""

    list_display = ('id', 'user', 'author')
    search_fields = ('user__username', 'author__username')
    list_filter = ('author',)
