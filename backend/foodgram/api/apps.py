"""Приложеие."""
from django.apps import AppConfig


class ApiConfig(AppConfig):
    """Конфигурация апи."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'

    verbose_name = 'Апи'
