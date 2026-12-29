"""Модели рецептов."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import models
from django.utils.text import slugify

from .constants import (
    MAX_INGREDIENT_NAME_LENGTH,
    MAX_MEASUREMENT_UNIT_LENGTH,
    MAX_RECIPE_NAME_LENGTH,
    MAX_TAG_NAME_LENGTH,
    MAX_TAG_SLUG_LENGTH,
    RECIPE_IMAGE_UPLOAD_TO,
)
from .validators import (
    validate_amount_max,
    validate_amount_min,
    validate_cooking_time,
)

User = get_user_model()


class Recipe(models.Model):
    """Модель рецепта."""

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='recipes',
        verbose_name='Автор',
    )

    name = models.CharField(
        max_length=MAX_RECIPE_NAME_LENGTH,
        verbose_name='Название рецепта'
    )

    image = models.ImageField(
        upload_to=RECIPE_IMAGE_UPLOAD_TO,
        verbose_name='Изображение рецепта'
    )

    description = models.TextField(
        verbose_name='Описание рецепта'
    )

    ingredients: models.ManyToManyField[Ingredient, RecipeIngredient] = (
        models.ManyToManyField(
            'Ingredient',
            through='RecipeIngredient',
            related_name='recipes',
            verbose_name='Ингредиенты',
        )
    )

    tags: models.ManyToManyField[Tag, models.Model] = models.ManyToManyField(
        'Tag',
        related_name='recipes',
        verbose_name='Теги',
    )

    cooking_time = models.PositiveIntegerField(
        verbose_name='Время приготовления (в минутах)',
        help_text='Введите время приготовления в минутах',
        validators=[validate_cooking_time],
    )

    class Meta:
        """Мета настройки класса."""

        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
        ordering = ['-id']

        indexes = [
            models.Index(fields=['name'], name='recipe_name_idx'),
        ]

    def __str__(self):
        return f'{self.name}'


class Tag(models.Model):
    """Модель тега."""

    SLUGS = {
        'Завтрак': 'breakfast',
        'Обед': 'lunch',
        'Ужин': 'dinner',
    }

    name = models.CharField(
        max_length=MAX_TAG_NAME_LENGTH,
        unique=True,
        verbose_name='Название тега'
    )

    slug = models.SlugField(
        max_length=MAX_TAG_SLUG_LENGTH,
        unique=True,
        verbose_name='Слаг тега'
    )

    class Meta:
        """Мета настройки класса."""

        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']

    def __str__(self):
        """Текстовое прелставление."""
        return f'{self.name}'

    def save(self, *args, **kwargs):
        """Создание слага."""
        if not self.slug:
            self.slug = self.SLUGS.get(self.name) or slugify(
                self.name, allow_unicode=True
            )
        super().save(*args, **kwargs)


class Ingredient(models.Model):
    """Модель ингредиента."""

    name = models.CharField(
        max_length=MAX_INGREDIENT_NAME_LENGTH,
        unique=True,
        verbose_name='Название ингредиента'
    )

    measurement_unit = models.CharField(
        max_length=MAX_MEASUREMENT_UNIT_LENGTH,
        verbose_name='Единица измерения'
    )

    class Meta:
        """Мета настройки класса."""

        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'
        ordering = ['name']

    def __str__(self):
        """Текстовое представление."""
        return f'{self.name}'


class RecipeIngredient(models.Model):
    """Модель для связи рецептов и ингредиентов с указанием количества."""

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name='recipe_ingredients'
    )

    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        related_name='recipe_ingredients'
    )

    amount = models.PositiveIntegerField(
        verbose_name='Количество',
        help_text='Введите количество ингредиента',
        validators=[validate_amount_min, validate_amount_max],
    )

    class Meta:
        """Мета настройки класса."""

        verbose_name = 'Ингредиент рецепта'
        verbose_name_plural = 'Ингредиенты рецептов'
        ordering = ['recipe', 'ingredient']

        constraints = [
            models.UniqueConstraint(
                fields=['recipe', 'ingredient'],
                name='unique_recipe_ingredient'
            )
        ]

    def __str__(self):
        """Строковое представление."""
        return (
            f'{self.amount} {self.ingredient.measurement_unit} '
            f'{self.ingredient.name}'
        )


class UserFavoriteShoppingCart(models.Model):
    """Абстрактная модель для Favorite и ShoppingCart."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Пользователь',
        related_name='%(app_label)s_%(class)s'
    )

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        verbose_name='Рецепт',
        related_name='%(app_label)s_%(class)s'
    )

    class Meta:
        """Мета настройки класса."""

        abstract = True
        ordering = ['-id']

    def __str__(self):
        """Строковое представление."""
        return f'{self.user} → {self.recipe}'


class Favorite(UserFavoriteShoppingCart):
    """Модель для избранных рецептов."""

    class Meta:
        """Мета настройки класса."""

        verbose_name = 'Избраный рецепт'
        verbose_name_plural = 'Избранные рецепты'

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'recipe'],
                name='unique_favorite'
            )
        ]


class ShoppingCart(UserFavoriteShoppingCart):
    """Модель для корзины покупок."""

    class Meta:
        """Мета настройки класса."""

        verbose_name = 'Корзина покупок'
        verbose_name_plural = 'Корзины покупок'

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'recipe'],
                name='unique_shopping_cart'
            )
        ]
