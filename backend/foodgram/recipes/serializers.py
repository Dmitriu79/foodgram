"""Сериализаторы."""
from decimal import Decimal

from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from users.serializers import UserSerializer

from .models import (
    Favorite,
    Ingredient,
    Recipe,
    RecipeIngredient,
    ShoppingCart,
    Tag,
)
from .utilits import Base64ImageField


class TagSerializer(serializers.ModelSerializer):
    """Сериализатор тега."""

    class Meta:
        """Мета-настройки сериализатора."""
        model = Tag
        fields = ('id', 'name', 'slug')


class IngredientSerializer(serializers.ModelSerializer):
    """Сериализатор ингредиента."""

    class Meta:
        """Мета-настройки сериализатора."""
        model = Ingredient
        fields = ('id', 'name', 'measurement_unit')


class RecipeIngredientSerializer(serializers.ModelSerializer):
    """Сериализатор ингредиента в рецепте."""

    id = serializers.IntegerField(source='ingredient.id')
    name = serializers.CharField(source='ingredient.name')
    measurement_unit = serializers.CharField(
        source='ingredient.measurement_unit'
    )
    amount = serializers.DecimalField(
        max_digits=8,
        decimal_places=2,
        coerce_to_string=False,
    )

    class Meta:
        """Мета-настройки сериализатора."""
        model = RecipeIngredient
        fields = ('id', 'name', 'amount', 'measurement_unit')


class RecipeSerializer(serializers.ModelSerializer):
    """Сериализатор рецепта для чтения."""

    author = UserSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    ingredients = RecipeIngredientSerializer(
        source='recipe_ingredients', many=True, read_only=True
    )
    text = serializers.CharField(source='description', read_only=True)
    is_favorited = serializers.SerializerMethodField()
    is_in_shopping_cart = serializers.SerializerMethodField()

    class Meta:
        """Мета-настройки сериализатора."""
        model = Recipe
        fields = (
            'id', 'tags', 'author', 'ingredients', 'is_favorited',
            'is_in_shopping_cart', 'name', 'image', 'text', 'cooking_time',
        )

    def get_is_favorited(self, obj):
        """Проверяет, добавлен ли рецепт в избранное."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return Favorite.objects.filter(user=request.user, recipe=obj).exists()

    def get_is_in_shopping_cart(self, obj):
        """Проверяет, добавлен ли рецепт в корзину покупок."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return ShoppingCart.objects.filter(
            user=request.user, recipe=obj
        ).exists()


class RecipeIngredientWriteSerializer(serializers.ModelSerializer):
    """Сериализатор ингредиента при создании/обновлении рецепта."""

    id = serializers.PrimaryKeyRelatedField(queryset=Ingredient.objects.all())
    amount = serializers.DecimalField(
        max_digits=8, decimal_places=2, min_value=Decimal('1')
    )

    class Meta:
        """Мета-настройки сериализатора."""
        model = RecipeIngredient
        fields = ('id', 'amount')


class RecipeCreateSerializer(serializers.ModelSerializer):
    """Сериализатор создания и обновления рецепта."""

    author = serializers.HiddenField(default=serializers.CurrentUserDefault())
    ingredients = RecipeIngredientWriteSerializer(many=True)
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True
    )
    image = Base64ImageField(required=True)
    text = serializers.CharField(source='description')

    class Meta:
        """Мета-настройки сериализатора."""
        model = Recipe
        fields = (
            'id', 'tags', 'author', 'ingredients',
            'name', 'image', 'text', 'cooking_time',
        )

    def validate_ingredients(self, value):
        """Валидирует список ингредиентов рецепта."""
        if not value:
            raise serializers.ValidationError(
                'Необходимо указать хотя бы один ингредиент'
            )
        ids = [
            item['id'].pk if hasattr(item['id'], 'pk') else item['id']
            for item in value
        ]
        if len(set(ids)) != len(ids):
            raise serializers.ValidationError(
                'Один и тот же ингредиент не может быть указан несколько раз'
            )
        return value

    def validate_tags(self, value):
        """Валидирует список тегов."""
        if not value:
            raise serializers.ValidationError(
                'Необходимо указать хотя бы один тег'
            )
        ids = [tag.pk for tag in value]
        if len(set(ids)) != len(ids):
            raise serializers.ValidationError(
                'Теги не должны повторяться'
            )
        return value

    def validate_cooking_time(self, value):
        """Валидирует время приготовления."""
        if value < 1:
            raise serializers.ValidationError(
                'Время приготовления должно быть больше 0'
            )
        return value

    def validate(self, attrs):
        """Проверка входных данных."""
        if self.instance is not None:
            for field in ('ingredients', 'tags'):
                if field not in self.initial_data:
                    raise serializers.ValidationError({
                        field: ['Обязательное поле.']
                    })
        return attrs

    def create(self, validated_data):
        """Создаёт рецепт и связанные ингредиенты."""
        ingredients = validated_data.pop('ingredients')
        tags = validated_data.pop('tags')
        recipe = Recipe.objects.create(**validated_data)
        recipe.tags.set(tags)
        RecipeIngredient.objects.bulk_create([
            RecipeIngredient(
                recipe=recipe,
                ingredient=item['id'],
                amount=item['amount'],
            ) for item in ingredients
        ])
        return recipe

    def update(self, instance, validated_data):
        """Обновляет рецепт и пересоздаёт ингредиенты."""
        ingredients = validated_data.pop('ingredients', None)
        tags = validated_data.pop('tags', None)
        instance = super().update(instance, validated_data)
        if tags is not None:
            instance.tags.set(tags)
        if ingredients is not None:
            instance.recipe_ingredients.all().delete()
            RecipeIngredient.objects.bulk_create([
                RecipeIngredient(
                    recipe=instance,
                    ingredient=item['id'],
                    amount=item['amount'],
                ) for item in ingredients
            ])
        return instance

    def to_representation(self, instance):
        """Возвращает полное представление рецепта."""
        return RecipeSerializer(instance, context=self.context).data


class FavoriteSerializer(serializers.ModelSerializer):
    """Сериализатор избранного рецепта."""

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        """Мета-настройки сериализатора."""
        model = Favorite
        fields = ('recipe', 'user')
        validators = [
            UniqueTogetherValidator(
                queryset=Favorite.objects.all(),
                fields=('recipe', 'user'),
                message='Рецепт уже в избранном'
            )
        ]


class ShoppingCartSerializer(serializers.ModelSerializer):
    """Сериализатор корзины покупок."""

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        """Мета-настройки сериализатора."""
        model = ShoppingCart
        fields = ('recipe', 'user')
        validators = [
            UniqueTogetherValidator(
                queryset=ShoppingCart.objects.all(),
                fields=('recipe', 'user'),
                message='Рецепт уже в корзине'
            )
        ]
