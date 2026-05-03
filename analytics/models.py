from django.db import models
from django.contrib.auth.models import User


class InstagramPost(models.Model):
    """Публикация в Instagram ИТК"""
    post_id = models.CharField(max_length=100, unique=True, verbose_name="ID поста")
    caption = models.TextField(verbose_name="Подпись поста")
    likes = models.IntegerField(default=0, verbose_name="Лайки")
    comments = models.IntegerField(default=0, verbose_name="Комментарии")
    reach = models.IntegerField(default=0, verbose_name="Охват")
    published_at = models.DateTimeField(verbose_name="Дата публикации")
    post_type = models.CharField(
        max_length=20,
        choices=[('photo', 'Фото'), ('video', 'Видео'), ('reel', 'Reel'), ('carousel', 'Карусель')],
        default='photo',
        verbose_name="Тип поста"
    )
    topic = models.CharField(
        max_length=50,
        choices=[
            ('event', 'Мероприятие'),
            ('education', 'Обучение'),
            ('achievement', 'Достижение'),
            ('recruitment', 'Набор студентов'),
            ('news', 'Новости'),
            ('other', 'Другое'),
        ],
        default='news',
        verbose_name="Тема"
    )

    class Meta:
        verbose_name = "Пост Instagram"
        verbose_name_plural = "Посты Instagram"
        ordering = ['-published_at']

    def __str__(self):
        return f"Пост от {self.published_at.strftime('%d.%m.%Y')} | ❤️ {self.likes}"


class InstagramReview(models.Model):
    """Отзыв/комментарий в Instagram"""
    SENTIMENT_CHOICES = [
        ('positive', 'Положительный'),
        ('negative', 'Отрицательный'),
        ('neutral', 'Нейтральный'),
    ]
    post = models.ForeignKey(
        InstagramPost, on_delete=models.CASCADE,
        related_name='reviews', null=True, blank=True,
        verbose_name="Пост"
    )
    author = models.CharField(max_length=100, verbose_name="Автор")
    text = models.TextField(verbose_name="Текст отзыва")
    sentiment = models.CharField(max_length=20, choices=SENTIMENT_CHOICES, verbose_name="Тональность")
    likes = models.IntegerField(default=0, verbose_name="Лайки")
    created_at = models.DateTimeField(verbose_name="Дата")
    topic = models.CharField(
        max_length=50,
        choices=[
            ('teachers', 'Преподаватели'),
            ('programs', 'Программы обучения'),
            ('facilities', 'Инфраструктура'),
            ('management', 'Администрация'),
            ('events', 'Мероприятия'),
            ('general', 'Общее'),
        ],
        default='general',
        verbose_name="Тема"
    )

    class Meta:
        verbose_name = "Отзыв Instagram"
        verbose_name_plural = "Отзывы Instagram"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author} | {self.get_sentiment_display()} | {self.created_at.strftime('%d.%m.%Y')}"


class GISReview(models.Model):
    """Отзыв с 2GIS"""
    SENTIMENT_CHOICES = [
        ('positive', 'Положительный'),
        ('negative', 'Отрицательный'),
        ('neutral', 'Нейтральный'),
    ]
    author = models.CharField(max_length=100, verbose_name="Автор")
    text = models.TextField(verbose_name="Текст отзыва")
    rating = models.IntegerField(default=5, verbose_name="Оценка (1-5)")
    sentiment = models.CharField(max_length=20, choices=SENTIMENT_CHOICES, verbose_name="Тональность")
    created_at = models.DateTimeField(verbose_name="Дата")
    is_replied = models.BooleanField(default=False, verbose_name="Получил ответ")
    topic = models.CharField(
        max_length=50,
        choices=[
            ('teachers', 'Преподаватели'),
            ('programs', 'Программы обучения'),
            ('facilities', 'Инфраструктура'),
            ('management', 'Администрация'),
            ('events', 'Мероприятия'),
            ('general', 'Общее'),
        ],
        default='general',
        verbose_name="Тема"
    )

    class Meta:
        verbose_name = "Отзыв 2GIS"
        verbose_name_plural = "Отзывы 2GIS"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.author} | ⭐{self.rating} | {self.created_at.strftime('%d.%m.%Y')}"


class CompetitorCollege(models.Model):
    """Данные о конкурентах для сравнения"""
    name = models.CharField(max_length=200, verbose_name="Название колледжа")
    instagram_followers = models.IntegerField(default=0, verbose_name="Подписчики Instagram")
    instagram_posts = models.IntegerField(default=0, verbose_name="Постов в Instagram")
    instagram_avg_likes = models.FloatField(default=0, verbose_name="Среднее кол-во лайков")
    gis_rating = models.FloatField(default=0, verbose_name="Рейтинг 2GIS")
    gis_reviews_count = models.IntegerField(default=0, verbose_name="Отзывов на 2GIS")
    is_our_college = models.BooleanField(default=False, verbose_name="Наш колледж")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлено")

    class Meta:
        verbose_name = "Колледж (конкурент)"
        verbose_name_plural = "Колледжи (конкуренты)"

    def __str__(self):
        return self.name
