"""Кастомная пагинация."""
from rest_framework.pagination import PageNumberPagination

from .constants import LIMIT_QUERY_PARAM, PAGE_SIZE


class LimitPagePagination(PageNumberPagination):
    """Пагинация с возможностью указания количества записей на странице."""

    page_size_query_param = LIMIT_QUERY_PARAM
    page_size = PAGE_SIZE
    max_page_size = 50
