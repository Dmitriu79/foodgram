"""Модели пользователей."""
from typing import ClassVar

from django.contrib.auth.models import AbstractUser
from django.db import models

from .constants import (
    AVATAR_UPLOAD_TO,
    MAX_EMAIL_LENGTH,
    MAX_FIRST_NAME_LENGTH,
    MAX_LAST_NAME_LENGTH,
)
from .managers import UserManager


class User(AbstractUser):
    """Кастомная модель пользователя."""

    first_name = models.CharField(
        max_length=MAX_FIRST_NAME_LENGTH,
        verbose_name='Имя'
    )
    last_name = models.CharField(
        max_length=MAX_LAST_NAME_LENGTH,
        verbose_name='Фамилия'
    )
    email = models.EmailField(
        unique=True,
        max_length=MAX_EMAIL_LENGTH,
        verbose_name='Емаил'
    )
    avatar = models.ImageField(
        upload_to=AVATAR_UPLOAD_TO,
        blank=True,
        verbose_name='Аватар'
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    objects: ClassVar[UserManager["User"]] = UserManager()

    class Meta:
        """Мета-настройки модели."""
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        """Строковое представление."""
        return f'{self.username}'


class Follow(models.Model):
    """Модель подписки."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='following',
        verbose_name='Подписчик'
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='followers',
        verbose_name='Подписанный'
    )

    class Meta:
        """Мета настройки модели."""

        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'
        ordering = ['-id']

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'author'],
                name='unique_follow'
            )
        ]

    def __str__(self):
        """Строковое представление."""
        return f'{self.user} подписчик {self.author}'
