"""Представление пользователей."""
from django.shortcuts import get_object_or_404
from djoser.views import UserViewSet as DjoserUserViewSet
from rest_framework import permissions, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from recipes.pagination import LimitPagePagination

from .models import CustomUser, Follow
from .permissions import IsAuthorOrAdmin
from .serializers import (
    FollowCreateSerializer,
    FollowSerializer,
    UserCreateSerializer,
    UserSerializer,
)


class UserViewSet(DjoserUserViewSet):
    """Вьюсет для работы с пользователями."""

    queryset = CustomUser.objects.order_by('id')
    serializer_class = UserSerializer
    pagination_class = LimitPagePagination

    def get_permissions(self):
        if self.action in ('list', 'retrieve', 'create'):
            return [permissions.AllowAny()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsAuthorOrAdmin()]
        if self.action in ('me', 'subscribe', 'subscriptions'):
            return [IsAuthenticated()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        """Регистрирует нового пользователя."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            UserCreateSerializer(user, context={'request': request}).data,
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=False,
        methods=['get'],
        permission_classes=(permissions.IsAuthenticated,)
    )
    def me(self, request, *args, **kwargs):
        """Возвращает профиль текущего пользователя."""
        return Response(
            UserSerializer(request.user, context={'request': request}).data
        )

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=(permissions.IsAuthenticated,)
    )
    def subscribe(self, request, **kwargs):
        """Создаёт или удаляет подписку на автора."""
        author = get_object_or_404(CustomUser, pk=kwargs.get('id'))
        if request.method == 'POST':
            serializer = FollowCreateSerializer(
                data={'author': author.id},
                context={'request': request},
            )
            serializer.is_valid(raise_exception=True)
            serializer.save(user=request.user, author=author)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        deleted, _ = Follow.objects.filter(
            user=request.user,
            author=author,
        ).delete()
        if not deleted:
            return Response(
                {'detail': 'Подписка не найдена'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=False,
        methods=['get'],
        url_path='subscriptions',
        permission_classes=(permissions.IsAuthenticated,)
    )
    def subscriptions(self, request):
        """Возвращает список подписок текущего пользователя."""
        qs = Follow.objects.filter(
            user=request.user
        ).select_related('author')
        page = self.paginate_queryset(qs)
        serializer = FollowSerializer(
            page or qs, many=True, context={'request': request}
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)


class AvatarView(APIView):
    """Класс для работы с аватаром пользователя."""

    def put(self, request):
        """Обновляет аватар текущего пользователя."""
        if not request.data.get('avatar'):
            return Response(
                {'avatar': ['Обязательное поле.']},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = UserSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {'avatar': request.user.avatar.url
             if request.user.avatar else None}
        )

    def delete(self, request):
        """Удаляет аватар текущего пользователя."""
        request.user.avatar = None
        request.user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
