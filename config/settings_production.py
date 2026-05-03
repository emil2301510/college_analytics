"""
PRODUCTION settings для PythonAnywhere
Используйте этот файл при деплое: DJANGO_SETTINGS_MODULE=config.settings_production
"""
from .settings import *
import os

# ❗ ВАЖНО: отключить debug на продакшене
DEBUG = False

# Укажите ваш домен PythonAnywhere
ALLOWED_HOSTS = [
    'yourusername.pythonanywhere.com',
    '127.0.0.1',
    'localhost',
]

# Статические файлы для production
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# WhiteNoise для раздачи статики без Nginx
MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
