"""Кастомная пагинация."""
from rest_framework.pagination import PageNumberPagination


class LimitPagePagination(PageNumberPagination):
    """Пагинация с возможностью указания количества записей на странице."""
    page_size_query_param = 'limit'
    page_size = 6
    max_page_size = 50
