"""Настройка роутеров."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AvatarView, UserViewSet

router_v1 = DefaultRouter()
router_v1.register(r'users', UserViewSet, basename='users')

urlpatterns = [
    path('', include(router_v1.urls)),
    path('users/me/avatar/', AvatarView.as_view(), name='avatar'),
]
