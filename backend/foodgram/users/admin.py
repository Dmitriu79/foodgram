"""Настройка админ зоны."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import CustomUser, Follow


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Отображение пользователей в админке."""

    list_display = (
        'id', 'username', 'email', 'first_name', 'last_name', 'is_staff'
    )

    search_fields = ('username', 'email')

    ordering = ('id',)

    fieldsets = tuple(UserAdmin.fieldsets or ()) + (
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
