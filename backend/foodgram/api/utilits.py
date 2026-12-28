"""Утилиты."""
import base64

from django.core.files.base import ContentFile
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from rest_framework import serializers, status
from rest_framework.response import Response

from recipes.models import Recipe, RecipeIngredient

from .short_serializers import ShortRecipeSerializer


class Base64ImageField(serializers.ImageField):
    """Поле для получения изображения в формате base64."""

    def to_internal_value(self, data):
        """Получение изображения в формате base64."""
        if isinstance(data, str) and data.startswith('data:image'):
            head, imgstr = data.split(';base64,')
            ext = head.split('/')[-1]

            data = ContentFile(base64.b64decode(imgstr), name='temp.' + ext)

        return super().to_internal_value(data)


def toggle_related(model, request, pk):
    """Создание или удаление записи в избранном и корзине покупок."""
    recipe = get_object_or_404(Recipe, pk=pk)
    if request.method == 'POST':
        _, created = model.objects.get_or_create(
            user=request.user, recipe=recipe
        )
        if created:
            serializer = ShortRecipeSerializer(
                recipe, context={'request': request}
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(
            {'errors': 'Рецепт уже добавлен.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    deleted, _ = model.objects.filter(
        user=request.user, recipe=recipe
    ).delete()
    if not deleted:
        return Response(
            {'errors': 'Рецепта нет в списке.'},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return Response(status=status.HTTP_204_NO_CONTENT)


def build_shopping_list_text(user):
    """Подготовка данных корзины покупок для скачивания."""
    ingredients = (
        RecipeIngredient.objects
        .filter(recipe__recipes_shoppingcart__user=user)
        .values('ingredient__name', 'ingredient__measurement_unit')
        .annotate(total=Sum('amount'))
        .order_by('ingredient__name')
    )

    lines = [
        f"{i['ingredient__name']} "
        f"({i['ingredient__measurement_unit']}) — {i['total']}"
        for i in ingredients
    ]
    return '\n'.join(lines)
