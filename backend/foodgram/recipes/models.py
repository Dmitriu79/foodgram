"""Модели рецептов."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import models
from django.utils.text import slugify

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
        max_length=200,
        verbose_name='Название рецепта'
    )

    image = models.ImageField(
        upload_to='recipes/images/',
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
    )

    def __str__(self):
        return f'{self.name}'

    class Meta:
        """Мета настройки класса."""

        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
        ordering = ['-id']

        indexes = [
            models.Index(fields=['name'], name='recipe_name_idx'),
        ]


class Tag(models.Model):
    """Модель тега."""

    SLUGS = {
        'Завтрак': 'breakfast',
        'Обед': 'lunch',
        'Ужин': 'dinner',
    }

    name = models.CharField(
        max_length=200,
        unique=True,
        verbose_name='Название тега'
    )

    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='Слаг тега'
    )

    def save(self, *args, **kwargs):
        """Создание слага."""
        if not self.slug:
            self.slug = self.SLUGS.get(self.name) or slugify(
                self.name, allow_unicode=True
            )
        super().save(*args, **kwargs)

    def __str__(self):
        """Текстовое прелставление."""
        return f'{self.name}'

    class Meta:
        """Мета настройки класса."""
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']


class Ingredient(models.Model):
    """Модель ингредиента."""

    name = models.CharField(
        max_length=200,
        unique=True,
        verbose_name='Название ингредиента'
    )

    measurement_unit = models.CharField(
        max_length=200,
        verbose_name='Единица измерения'
    )

    def __str__(self):
        """Текстовое представление."""
        return f'{self.name}'

    class Meta:
        """Мета настройки класса."""

        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'
        ordering = ['name']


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
        related_name='ingredient_recipes'
    )

    amount = models.DecimalField(
        verbose_name='Количество',
        help_text='Введите количество ингредиента',
        max_digits=8,
        decimal_places=2
    )

    def __str__(self):
        """Тестовое представление."""
        return (
            f'{self.amount} {self.ingredient.measurement_unit} '
            f'{self.ingredient.name}'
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

    def __str__(self):
        """Тестовое представление."""
        return f'{self.user} → {self.recipe}'

    class Meta:
        """Мета настройки класса."""

        abstract = True
        ordering = ['-id']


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
