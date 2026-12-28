"""Константы приложения recipes."""
from pathlib import Path

# Длины полей
MAX_RECIPE_NAME_LENGTH = 200
MAX_TAG_NAME_LENGTH = 200
MAX_TAG_SLUG_LENGTH = 200
MAX_INGREDIENT_NAME_LENGTH = 200
MAX_MEASUREMENT_UNIT_LENGTH = 200

# Время приготовления
MIN_COOKING_TIME = 1

# Кол-во ингредиентов
MIN_AMOUNT = 1
MAX_AMOUNT = 2147483647

# Пути загрузки
RECIPE_IMAGE_UPLOAD_TO = 'recipes/images/'

"""Константы для загрузки данных."""

DATA_DIR = Path('/app/data')
INGREDIENTS_FILE = 'ingredients.json'
TAGS_FILE = 'tags.json'
ENCODING = 'utf-8'
