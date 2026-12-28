"""Комманды по загрузке ингредиентов."""
import json

from django.core.management.base import BaseCommand

from recipes.constants import DATA_DIR, ENCODING, INGREDIENTS_FILE, TAGS_FILE
from recipes.models import Ingredient, Tag


class Command(BaseCommand):
    'Загружает ингредиенты и теги без дублей'

    def handle(self, *args, **options):
        base = DATA_DIR

        # Ингредиенты
        with open(base / INGREDIENTS_FILE, encoding=ENCODING) as f:
            data = json.load(f)
        Ingredient.objects.bulk_create(
            [
                Ingredient(
                    name=item['name'],
                    measurement_unit=item['measurement_unit']
                )
                for item in data
            ],
            ignore_conflicts=True
        )
        self.stdout.write(f'Ингредиенты: обработано {len(data)}')

        # Теги
        tags_file = base / TAGS_FILE
        if tags_file.exists():
            with open(tags_file, encoding=ENCODING) as f:
                tags = json.load(f)
            for t in tags:
                Tag.objects.get_or_create(name=t['name'])
            self.stdout.write(f'Теги: обработано {len(tags)}')
