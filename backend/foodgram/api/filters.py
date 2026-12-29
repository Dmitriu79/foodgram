"""Фильтры рецептов."""

from django_filters import rest_framework as filters

from recipes.models import Recipe


class RecipeFilter(filters.FilterSet):
    """Фильтр для списка рецептов."""

    is_favorited = filters.BooleanFilter(
        method='filter_is_favorited'
    )
    is_in_shopping_cart = filters.BooleanFilter(
        method='filter_is_in_shopping_cart'
    )
    tags = filters.AllValuesMultipleFilter(field_name='tags__slug')

    class Meta:
        model = Recipe
        fields = ('is_favorited', 'is_in_shopping_cart', 'author', 'tags')

    def filter_is_favorited(self, queryset, _name, value):
        """Фильтр избранного."""
        if value and self.request.user.is_authenticated:
            return queryset.filter(
                recipes_favorite__user=self.request.user
            )
        return queryset

    def filter_is_in_shopping_cart(self, queryset, _name, value):
        """Фильтр корзины покупок."""
        if value and self.request.user.is_authenticated:
            return queryset.filter(
                recipes_shoppingcart__user=self.request.user
            )
        return queryset
