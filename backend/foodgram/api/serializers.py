"""Сериализаторы."""

from django.contrib.auth import get_user_model
from djoser.serializers import UserSerializer as BaseUserSerializer
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from recipes.models import (
    Favorite,
    Ingredient,
    Recipe,
    RecipeIngredient,
    ShoppingCart,
    Tag,
)
from users.models import Follow

from .constants import MIN_COOKING_TIME
from .short_serializers import ShortRecipeSerializer
from .utilits import Base64ImageField

User = get_user_model()


class UserSerializer(BaseUserSerializer):
    """Сериализатор профиля пользователя."""

    avatar = Base64ImageField(required=False)
    is_subscribed = serializers.SerializerMethodField()

    class Meta(BaseUserSerializer.Meta):
        """Мета-настройки сериализатора."""
        model = User
        fields: tuple[str, ...] = (
            'id', 'username', 'email', 'first_name', 'last_name',
            'avatar', 'is_subscribed',
        )

    def get_is_subscribed(self, obj):
        """Проверяет, подписан ли текущий пользователь на автора."""
        request = self.context.get('request')
        return bool(
            request
            and request.user.is_authenticated
            and request.user.following.filter(author=obj).exists()
        )


class FollowSerializer(UserSerializer):
    """Сериализатор подписки для чтения."""

    recipes = serializers.SerializerMethodField()
    recipes_count = serializers.SerializerMethodField()

    class Meta(UserSerializer.Meta):
        """Мета-настройки сериализатора."""
        model = User
        fields: tuple[str, ...] = UserSerializer.Meta.fields + (
            'recipes', 'recipes_count',
        )

    def to_representation(self, instance):
        """Сериализует автора подписки, а не саму подписку."""
        return super().to_representation(instance.author)

    def get_recipes(self, obj):
        """Возвращает список рецептов автора с учётом recipes_limit."""
        request = self.context.get('request')
        limit = (
            request.query_params.get('recipes_limit') if request else None
        )
        recipes_author = Recipe.objects.filter(
            author=obj
        ).order_by('-id')

        try:
            if limit is not None:
                recipes_author = recipes_author[:int(limit)]

        except (TypeError, ValueError):
            pass

        return ShortRecipeSerializer(
            recipes_author, many=True, context=self.context
        ).data

    def get_recipes_count(self, obj):
        """Возвращает общее количество рецептов автора."""
        return Recipe.objects.filter(author=obj).count()


class FollowCreateSerializer(serializers.ModelSerializer):
    """Сериализатор создания подписки."""

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        """Мета-настройки сериализатора."""
        model = Follow
        fields: tuple[str, ...] = ('user', 'author')
        validators = [
            UniqueTogetherValidator(
                queryset=Follow.objects.all(),
                fields=('user', 'author'),
                message='Вы уже подписаны на этого автора'
            )
        ]

    def validate(self, attrs):
        """Запрещает подписку пользователя на самого себя."""
        user = attrs.get('user')
        author = attrs.get('author')
        if user and author and user.pk == author.pk:
            raise serializers.ValidationError(
                'Вы не можете подписаться на себя'
            )
        return attrs

    def to_representation(self, instance):
        """Возвращает представление подписки через FollowSerializer."""
        return FollowSerializer(instance, context=self.context).data


class TagSerializer(serializers.ModelSerializer):
    """Сериализатор тега."""

    class Meta:
        """Мета-настройки сериализатора."""
        model = Tag
        fields: tuple[str, ...] = ('id', 'name', 'slug')


class IngredientSerializer(serializers.ModelSerializer):
    """Сериализатор ингредиента."""

    class Meta:
        """Мета-настройки сериализатора."""
        model = Ingredient
        fields: tuple[str, ...] = ('id', 'name', 'measurement_unit')


class RecipeIngredientSerializer(serializers.ModelSerializer):
    """Сериализатор ингредиента в рецепте."""

    id = serializers.IntegerField(source='ingredient.id')
    name = serializers.CharField(source='ingredient.name')
    measurement_unit = serializers.CharField(
        source='ingredient.measurement_unit'
    )
    amount = serializers.IntegerField(min_value=1)

    class Meta:
        """Мета-настройки сериализатора."""
        model = RecipeIngredient
        fields: tuple[str, ...] = ('id', 'name', 'amount', 'measurement_unit')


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
        fields: tuple[str, ...] = (
            'id', 'tags', 'author', 'ingredients', 'is_favorited',
            'is_in_shopping_cart', 'name', 'image', 'text', 'cooking_time',
        )

    def get_is_favorited(self, obj):
        """Проверяет, добавлен ли рецепт в избранное."""
        request = self.context.get('request')
        return bool(
            request and request.user.is_authenticated
            and obj.recipes_favorite.filter(user=request.user).exists()
        )

    def get_is_in_shopping_cart(self, obj):
        """Проверяет, добавлен ли рецепт в корзину покупок."""
        request = self.context.get('request')
        return bool(
            request and request.user.is_authenticated
            and obj.recipes_shoppingcart.filter(user=request.user).exists()
        )


class RecipeIngredientWriteSerializer(serializers.ModelSerializer):
    """Сериализатор ингредиента при создании/обновлении рецепта."""

    id = serializers.PrimaryKeyRelatedField(queryset=Ingredient.objects.all())
    amount = serializers.IntegerField(min_value=1)

    class Meta:
        """Мета-настройки сериализатора."""
        model = RecipeIngredient
        fields: tuple[str, ...] = ('id', 'amount')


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
        fields: tuple[str, ...] = (
            'id', 'tags', 'author', 'ingredients',
            'name', 'image', 'text', 'cooking_time',
        )

    def validate(self, attrs):
        """Проверка входных данных."""
        tags = attrs.get('tags')
        ingredients = attrs.get('ingredients')
        cooking_time = attrs.get('cooking_time')

        if 'tags' not in self.initial_data:
            raise serializers.ValidationError(
                {'tags': ['Необходимо указать хотя бы один тег']}
            )
        if tags is not None:
            if not tags:
                raise serializers.ValidationError(
                    {'tags': ['Необходимо указать хотя бы один тег']}
                )
            tag_ids = [tag.pk for tag in tags]
            if len(set(tag_ids)) != len(tag_ids):
                raise serializers.ValidationError(
                    {'tags': ['Теги не должны повторяться']}
                )

        if 'ingredients' not in self.initial_data:
            raise serializers.ValidationError(
                {'ingredients': [
                    'Необходимо указать хотя бы один ингредиент'
                ]}
            )
        if ingredients is not None:
            if not ingredients:
                raise serializers.ValidationError(
                    {'ingredients': [
                        'Необходимо указать хотя бы один ингредиент'
                    ]}
                )
            ing_ids = [item['id'].pk for item in ingredients]
            if len(set(ing_ids)) != len(ing_ids):
                raise serializers.ValidationError(
                    {'ingredients': [
                        'Один и тот же ингредиент не может быть указан '
                        'несколько раз'
                    ]}
                )

        if cooking_time is not None and cooking_time < MIN_COOKING_TIME:
            raise serializers.ValidationError(
                {'cooking_time': [
                    (
                        f'Время приготовления должно быть больше '
                        f'{MIN_COOKING_TIME}'
                    )
                ]}
            )

        return attrs

    def _save_ingredients(self, recipe, ingredients_data):
        """Сохраняет ингредиенты рецепта."""
        recipe.recipe_ingredients.all().delete()
        RecipeIngredient.objects.bulk_create(
            RecipeIngredient(
                recipe=recipe,
                ingredient=item['id'],
                amount=item['amount'],
            )
            for item in ingredients_data
        )

    def create(self, validated_data):
        """Создаёт рецепт и связанные ингредиенты."""
        ingredients = validated_data.pop('ingredients')
        tags = validated_data.pop('tags')

        recipe = Recipe.objects.create(**validated_data)
        recipe.tags.set(tags)

        self._save_ingredients(recipe, ingredients)
        return recipe

    def update(self, instance, validated_data):
        """Обновляет рецепт и пересоздаёт ингредиенты."""
        ingredients = validated_data.pop('ingredients', None)
        tags = validated_data.pop('tags', None)

        instance.tags.set(tags)
        self._save_ingredients(instance, ingredients)

        return super().update(instance, validated_data)

    def to_representation(self, instance):
        """Возвращает полное представление рецепта."""
        return RecipeSerializer(instance, context=self.context).data


class FavoriteSerializer(serializers.ModelSerializer):
    """Сериализатор избранного рецепта."""

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        """Мета-настройки сериализатора."""
        model = Favorite
        fields: tuple[str, ...] = ('recipe', 'user')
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
        fields: tuple[str, ...] = ('recipe', 'user')
        validators = [
            UniqueTogetherValidator(
                queryset=ShoppingCart.objects.all(),
                fields=('recipe', 'user'),
                message='Рецепт уже в корзине'
            )
        ]
