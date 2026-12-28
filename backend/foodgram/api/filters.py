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
    author = filters.NumberFilter(field_name='author__id')
    tags = filters.CharFilter(method='filter_tags')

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

    def filter_tags(self, queryset, _name, value):
        """Фильтр по нескольким тегам."""
        tags = self.request.query_params.getlist('tags')
        if not tags:
            tags = [t.strip() for t in value.split(',') if t.strip()]
        if tags:
            return queryset.filter(tags__slug__in=tags).distinct()
        return queryset
