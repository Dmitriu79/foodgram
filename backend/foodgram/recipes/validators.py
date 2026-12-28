"""Валидаторы приложения recipes."""

from django.core.validators import MaxValueValidator, MinValueValidator

from .constants import MAX_AMOUNT, MIN_AMOUNT, MIN_COOKING_TIME

validate_cooking_time = MinValueValidator(
    MIN_COOKING_TIME,
    message='Время приготовления должно быть больше 0',
)

validate_amount_min = MinValueValidator(
    MIN_AMOUNT, message='Количество должно быть больше 0'
)
validate_amount_max = MaxValueValidator(
    MAX_AMOUNT, message='Слишком большое количество'
)
