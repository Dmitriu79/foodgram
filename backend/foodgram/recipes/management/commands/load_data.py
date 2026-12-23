"""Комманды по загрузке ингредиентов."""
import json
from pathlib import Path

from django.core.management.base import BaseCommand

from recipes.models import Ingredient, Tag


class Command(BaseCommand):
    'Загружает ингредиенты и теги без дублей'

    def handle(self, *args, **options):
        base = Path('/app/data')

        # Ингредиенты
        with open(base / 'ingredients.json', encoding='utf-8') as f:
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
        tags_file = base / 'tags.json'
        if tags_file.exists():
            with open(tags_file, encoding='utf-8') as f:
                tags = json.load(f)
            for t in tags:
                Tag.objects.get_or_create(name=t['name'])
            self.stdout.write(f'Теги: обработано {len(tags)}')
