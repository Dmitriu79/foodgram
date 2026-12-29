"""Кастомные поля сериализаторов."""
import base64

from django.core.files.base import ContentFile
from rest_framework import serializers


class Base64ImageField(serializers.ImageField):
    """Поле для получения изображения в формате base64."""

    def to_internal_value(self, data):
        """Получение изображения в формате base64."""
        if isinstance(data, str) and data.startswith('data:image'):
            head, imgstr = data.split(';base64,')
            ext = head.split('/')[-1]

            data = ContentFile(base64.b64decode(imgstr), name='temp.' + ext)

        return super().to_internal_value(data)
