"""Админ зона рецептов."""
from django.contrib import admin
from django.db.models import Count

from recipes.models import (
    Favorite,
    Ingredient,
    Recipe,
    RecipeIngredient,
    ShoppingCart,
    Tag,
)

admin.site.empty_value_display = '-пусто-'


class RecipeIngredientInLine(admin.StackedInline):
    """Встраиваемая модель для отображения ингредиентов в админке рецептов."""
    model = RecipeIngredient
    extra = 0


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    """Админка модели рецепта."""

    inlines = (RecipeIngredientInLine,)

    filter_horizontal = ('tags',)

    list_display = (
        'id',
        'author',
        'name',
        'description',
        'cooking_time',
        'favorites_count',
    )

    list_editable = ('name', 'description', 'cooking_time')

    search_fields = ('author', 'name')

    list_filter = ('author', 'name', 'tags', 'cooking_time')

    list_display_links = ('id', 'author')

    readonly_fields = ('favorites_count', )

    def get_queryset(self, request):
        """Считает кол-во добавлений в избранное."""
        queryset = super().get_queryset(request)
        return queryset.annotate(
            favorites_count=Count('recipes_favorite')
        )

    @admin.display(description='В избранном', ordering='favorites_count')
    def favorites_count(self, obj):
        """Вывод общего числа добавления в избранное."""
        return obj.favorites_count


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    """Админка модели тега."""

    list_display = ('id', 'name', 'slug')

    list_editable = ('name', 'slug')

    search_fields = ('name', 'slug')

    list_filter = ('name', 'slug')

    list_display_links = ('id',)


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    """Админка модели ингредиента."""

    list_display = ('id', 'name', 'measurement_unit')

    list_editable = ('name', 'measurement_unit')

    search_fields = ('name', 'measurement_unit')

    list_filter = ('name', 'measurement_unit')

    list_display_links = ('id',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    """Админка модели избранного."""

    list_display = ('id', 'user', 'recipe')

    search_fields = ('user', 'recipe')

    list_filter = ('user', 'recipe')

    list_display_links = ('id', 'user', 'recipe')


@admin.register(ShoppingCart)
class ShoppingCartAdmin(admin.ModelAdmin):
    """Админка модели корзины покупок."""

    list_display = ('id', 'user', 'recipe')

    search_fields = ('user', 'recipe')

    list_filter = ('user', 'recipe')

    list_display_links = ('id', 'user', 'recipe')
