"""Сериалайзеры пользователей."""
from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer
from djoser.serializers import UserSerializer as BaseUserSerializer
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from recipes.models import Recipe
from recipes.short_serializers import ShortRecipeSerializer
from recipes.utilits import Base64ImageField

from .models import CustomUser, Follow


class UserCreateSerializer(BaseUserCreateSerializer):
    """Сериализатор регистрации пользователя."""

    class Meta(BaseUserCreateSerializer.Meta):
        """Мета-настройки сериализатора."""
        model = CustomUser
        fields = (
            'id', 'username', 'password', 'email', 'first_name', 'last_name'
        )


class UserSerializer(BaseUserSerializer):
    """Сериализатор профиля пользователя."""

    avatar = Base64ImageField(required=False)
    is_subscribed = serializers.SerializerMethodField()

    class Meta(BaseUserSerializer.Meta):
        """Мета-настройки сериализатора."""
        model = CustomUser
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name',
            'avatar', 'is_subscribed',
        )

    def get_is_subscribed(self, obj):
        """Проверяет, подписан ли текущий пользователь на автора."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return Follow.objects.filter(
            user=request.user, author=obj
        ).exists()


class FollowSerializer(serializers.ModelSerializer):
    """Сериализатор подписки для чтения."""

    email = serializers.EmailField(source='author.email', read_only=True)
    id = serializers.IntegerField(source='author.id', read_only=True)
    username = serializers.CharField(source='author.username', read_only=True)
    first_name = serializers.CharField(
        source='author.first_name', read_only=True
    )
    last_name = serializers.CharField(
        source='author.last_name', read_only=True
    )
    avatar = serializers.SerializerMethodField()
    is_subscribed = serializers.SerializerMethodField()
    recipes = serializers.SerializerMethodField()
    recipes_count = serializers.SerializerMethodField()

    class Meta:
        """Мета-настройки сериализатора."""
        model = Follow
        fields = (
            'email', 'id', 'username', 'first_name', 'last_name',
            'is_subscribed', 'recipes', 'recipes_count', 'avatar',
        )

    def get_avatar(self, obj):
        """Возвращает URL аватара автора или None."""
        if obj.author.avatar:
            return obj.author.avatar.url
        return None

    def get_is_subscribed(self, _obj):
        """Всегда True для списка подписок."""
        return True

    def get_recipes(self, obj):
        """Возвращает список рецептов автора с учётом recipes_limit."""
        request = self.context.get('request')
        limit = (
            request.query_params.get('recipes_limit', 10) if request else 10
        )
        try:
            limit = int(limit)
        except (TypeError, ValueError):
            limit = 10

        recipes_author = Recipe.objects.filter(
            author=obj.author
        ).order_by('-id')[:limit]

        return ShortRecipeSerializer(
            recipes_author, many=True, context=self.context
        ).data

    def get_recipes_count(self, obj):
        """Возвращает общее количество рецептов автора."""
        return Recipe.objects.filter(author=obj.author).count()


class FollowCreateSerializer(serializers.ModelSerializer):
    """Сериализатор создания подписки."""

    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        """Мета-настройки сериализатора."""
        model = Follow
        fields = ('user', 'author')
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
