import json
import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from analytics.models import InstagramPost, InstagramReview, GISReview, CompetitorCollege
from django.utils.dateparse import parse_datetime


class Command(BaseCommand):
    help = 'Импортирует данные аналитики из JSON файла (Instagram, 2GIS, конкуренты)'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str, help='Путь к JSON файлу')

    def handle(self, *args, **kwargs):
        json_file = kwargs['json_file']

        if not os.path.exists(json_file):
            self.stdout.write(self.style.ERROR(f'Файл {json_file} не найден!'))
            return

        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Создание admin-пользователя
        admin_data = data.get('admin_user', {})
        if admin_data:
            user, created = User.objects.get_or_create(username=admin_data['username'])
            if created:
                user.set_password(admin_data['password'])
                user.email = admin_data.get('email', '')
                user.first_name = admin_data.get('first_name', '')
                user.last_name = admin_data.get('last_name', '')
                user.is_staff = True
                user.is_superuser = True
                user.save()
                self.stdout.write(self.style.SUCCESS(f'✅ Создан admin-пользователь: {user.username}'))
            else:
                self.stdout.write(f'ℹ️  Пользователь {user.username} уже существует')

        # Instagram посты
        posts_count = 0
        for p in data.get('instagram_posts', []):
            post, created = InstagramPost.objects.get_or_create(
                post_id=p['post_id'],
                defaults={
                    'caption': p['caption'],
                    'likes': p['likes'],
                    'comments': p['comments'],
                    'reach': p['reach'],
                    'published_at': parse_datetime(p['published_at']),
                    'post_type': p['post_type'],
                    'topic': p['topic'],
                }
            )
            if created:
                posts_count += 1
        self.stdout.write(self.style.SUCCESS(f'✅ Instagram посты: {posts_count} добавлено'))

        # Instagram отзывы
        ig_reviews_count = 0
        for r in data.get('instagram_reviews', []):
            try:
                review, created = InstagramReview.objects.get_or_create(
                    author=r['author'],
                    created_at=parse_datetime(r['created_at']),
                    defaults={
                        'text': r['text'],
                        'sentiment': r['sentiment'],
                        'likes': r['likes'],
                        'topic': r['topic'],
                    }
                )
                if created:
                    ig_reviews_count += 1
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'⚠️  Ошибка отзыва Instagram {r["author"]}: {e}'))
        self.stdout.write(self.style.SUCCESS(f'✅ Instagram отзывы: {ig_reviews_count} добавлено'))

        # 2GIS отзывы
        gis_count = 0
        for r in data.get('gis_reviews', []):
            try:
                review, created = GISReview.objects.get_or_create(
                    author=r['author'],
                    created_at=parse_datetime(r['created_at']),
                    defaults={
                        'text': r['text'],
                        'rating': r['rating'],
                        'sentiment': r['sentiment'],
                        'is_replied': r['is_replied'],
                        'topic': r['topic'],
                    }
                )
                if created:
                    gis_count += 1
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'⚠️  Ошибка отзыва 2GIS {r["author"]}: {e}'))
        self.stdout.write(self.style.SUCCESS(f'✅ 2GIS отзывы: {gis_count} добавлено'))

        # Конкуренты
        comp_count = 0
        for c in data.get('competitors', []):
            college, created = CompetitorCollege.objects.get_or_create(
                name=c['name'],
                defaults={
                    'instagram_followers': c['instagram_followers'],
                    'instagram_posts': c['instagram_posts'],
                    'instagram_avg_likes': c['instagram_avg_likes'],
                    'gis_rating': c['gis_rating'],
                    'gis_reviews_count': c['gis_reviews_count'],
                    'is_our_college': c['is_our_college'],
                }
            )
            if created:
                comp_count += 1
        self.stdout.write(self.style.SUCCESS(f'✅ Колледжи-конкуренты: {comp_count} добавлено'))

        self.stdout.write(self.style.SUCCESS('\n🎉 Импорт данных 2026 успешно завершён!'))
