"""Краткий сериализатор рецепта."""
from rest_framework import serializers

from recipes.models import Recipe


class ShortRecipeSerializer(serializers.ModelSerializer):
    """Краткий сериализатор рецепта."""

    class Meta:
        """Мета-настройки сериализатора."""
        model = Recipe
        fields = ('id', 'name', 'image', 'cooking_time')
