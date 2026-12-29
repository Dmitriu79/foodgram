"""Утилиты."""
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response

from recipes.models import Recipe, RecipeIngredient

from .short_serializers import ShortRecipeSerializer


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


def create_shopping_cart_response(text: str) -> HttpResponse:
    """Формирует Http ответ для скачивания файла покупок."""
    response = HttpResponse(
        text,
        content_type='text/plain; charset=utf-8',
    )
    response['Content-Disposition'] = (
        'attachment; filename="shopping_cart.txt"'
    )
    return response
