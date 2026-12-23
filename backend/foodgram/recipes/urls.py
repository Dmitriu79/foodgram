"""Настройка маршрутов."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import IngredientViewSet, RecipeViewSet, ShortLinkView, TagViewSet

router_v1 = DefaultRouter()
router_v1.register(r'tags', TagViewSet, basename='tags')
router_v1.register(r'ingredients', IngredientViewSet, basename='ingredients')
router_v1.register(r'recipes', RecipeViewSet, basename='recipes')

urlpatterns = [
    path('', include(router_v1.urls)),
    path(
        'recipes/<int:pk>/get-link/',
        ShortLinkView.as_view(),
        name='short-link'
    ),
]
