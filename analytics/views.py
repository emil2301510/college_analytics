from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Avg, Q
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from datetime import timedelta
import json

from .models import InstagramPost, InstagramReview, GISReview, CompetitorCollege


def login_view(request):
    if request.user.is_authenticated:
        return redirect('analytics:dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('analytics:dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('analytics:login')


@login_required
def dashboard_view(request):
    """Главный дашборд — сводная аналитика"""

    # --- Основные счётчики ---
    total_ig_reviews = InstagramReview.objects.count()
    total_gis_reviews = GISReview.objects.count()
    ig_positive = InstagramReview.objects.filter(sentiment='positive').count()
    ig_negative = InstagramReview.objects.filter(sentiment='negative').count()
    gis_avg_rating = GISReview.objects.aggregate(avg=Avg('rating'))['avg'] or 0
    gis_positive = GISReview.objects.filter(sentiment='positive').count()
    gis_negative = GISReview.objects.filter(sentiment='negative').count()

    # --- Тренд отзывов Instagram по месяцам (2026) ---
    ig_monthly = (
        InstagramReview.objects
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(
            pos=Count('id', filter=Q(sentiment='positive')),
            neg=Count('id', filter=Q(sentiment='negative')),
        )
        .order_by('month')
    )
    ig_months = [obj['month'].strftime('%b %Y') for obj in ig_monthly]
    ig_pos_counts = [obj['pos'] for obj in ig_monthly]
    ig_neg_counts = [obj['neg'] for obj in ig_monthly]

    # --- Тренд отзывов 2GIS по месяцам ---
    gis_monthly = (
        GISReview.objects
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(
            pos=Count('id', filter=Q(sentiment='positive')),
            neg=Count('id', filter=Q(sentiment='negative')),
        )
        .order_by('month')
    )
    gis_months = [obj['month'].strftime('%b %Y') for obj in gis_monthly]
    gis_pos_list = [obj['pos'] for obj in gis_monthly]
    gis_neg_list = [obj['neg'] for obj in gis_monthly]

    # --- Сравнение с конкурентами ---
    colleges = CompetitorCollege.objects.all().order_by('-instagram_followers')
    college_names = [c.name for c in colleges]
    college_followers = [c.instagram_followers for c in colleges]
    college_gis_ratings = [c.gis_rating for c in colleges]

    # --- Топ посты Instagram ---
    top_posts = InstagramPost.objects.order_by('-likes')[:5]

    context = {
        'total_ig_reviews': total_ig_reviews,
        'total_gis_reviews': total_gis_reviews,
        'ig_positive': ig_positive,
        'ig_negative': ig_negative,
        'gis_avg_rating': round(gis_avg_rating, 1),
        'gis_positive': gis_positive,
        'gis_negative': gis_negative,

        'ig_months_json': json.dumps(ig_months),
        'ig_pos_json': json.dumps(ig_pos_counts),
        'ig_neg_json': json.dumps(ig_neg_counts),

        'gis_months_json': json.dumps(gis_months),
        'gis_pos_json': json.dumps(gis_pos_list),
        'gis_neg_json': json.dumps(gis_neg_list),

        'college_names_json': json.dumps(college_names),
        'college_followers_json': json.dumps(college_followers),
        'college_gis_ratings_json': json.dumps(college_gis_ratings),

        'top_posts': top_posts,
    }
    return render(request, 'dashboard.html', context)


@login_required
def instagram_view(request):
    """Детальная аналитика Instagram"""
    reviews = InstagramReview.objects.all().order_by('-created_at')
    posts = InstagramPost.objects.all().order_by('-published_at')

    sentiment_filter = request.GET.get('sentiment')
    topic_filter = request.GET.get('topic')
    if sentiment_filter:
        reviews = reviews.filter(sentiment=sentiment_filter)
    if topic_filter:
        reviews = reviews.filter(topic=topic_filter)

    # Распределение по темам
    topic_stats = (
        InstagramReview.objects
        .values('topic')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    topic_labels = [t['topic'] for t in topic_stats]
    topic_counts = [t['count'] for t in topic_stats]

    # Тип поста vs вовлечённость
    post_type_stats = (
        InstagramPost.objects
        .values('post_type')
        .annotate(avg_likes=Avg('likes'), avg_comments=Avg('comments'))
        .order_by('-avg_likes')
    )

    context = {
        'reviews': reviews[:50],
        'top_posts': posts[:10],
        'topic_labels_json': json.dumps(topic_labels),
        'topic_counts_json': json.dumps(topic_counts),
        'post_type_stats': list(post_type_stats),
        'sentiment_filter': sentiment_filter,
        'topic_filter': topic_filter,
    }
    return render(request, 'instagram.html', context)


@login_required
def gis_view(request):
    """Детальная аналитика 2GIS"""
    reviews = GISReview.objects.all().order_by('-created_at')

    sentiment_filter = request.GET.get('sentiment')
    rating_filter = request.GET.get('rating')
    if sentiment_filter:
        reviews = reviews.filter(sentiment=sentiment_filter)
    if rating_filter:
        reviews = reviews.filter(rating=rating_filter)

    # Распределение по оценкам
    rating_dist = (
        GISReview.objects
        .values('rating')
        .annotate(count=Count('id'))
        .order_by('rating')
    )
    rating_labels = [f"⭐{r['rating']}" for r in rating_dist]
    rating_counts = [r['count'] for r in rating_dist]

    # Темы отзывов
    topic_stats = (
        GISReview.objects
        .values('topic')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    avg_rating = GISReview.objects.aggregate(avg=Avg('rating'))['avg'] or 0
    replied_count = GISReview.objects.filter(is_replied=True).count()
    not_replied = GISReview.objects.filter(is_replied=False, sentiment='negative').count()

    context = {
        'reviews': reviews[:50],
        'rating_labels_json': json.dumps(rating_labels),
        'rating_counts_json': json.dumps(rating_counts),
        'topic_stats': list(topic_stats),
        'avg_rating': round(avg_rating, 1),
        'replied_count': replied_count,
        'not_replied_negative': not_replied,
        'sentiment_filter': sentiment_filter,
    }
    return render(request, 'gis.html', context)


@login_required
def comparison_view(request):
    """Сравнение с конкурентами"""
    colleges = CompetitorCollege.objects.all().order_by('-instagram_followers')

    names = [c.name for c in colleges]
    followers = [c.instagram_followers for c in colleges]
    gis_ratings = [c.gis_rating for c in colleges]
    avg_likes = [c.instagram_avg_likes for c in colleges]
    gis_reviews = [c.gis_reviews_count for c in colleges]

    context = {
        'colleges': colleges,
        'names_json': json.dumps(names),
        'followers_json': json.dumps(followers),
        'gis_ratings_json': json.dumps(gis_ratings),
        'avg_likes_json': json.dumps(avg_likes),
        'gis_reviews_json': json.dumps(gis_reviews),
    }
    return render(request, 'comparison.html', context)


@login_required
def recommendations_view(request):
    """AI-рекомендации по улучшению соц. сетей и 2GIS"""

    # Собираем статистику для контекста рекомендаций
    ig_negative_topics = (
        InstagramReview.objects
        .filter(sentiment='negative')
        .values('topic')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    gis_negative_topics = (
        GISReview.objects
        .filter(sentiment='negative')
        .values('topic')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    gis_unreplied = GISReview.objects.filter(is_replied=False, sentiment='negative').count()
    ig_avg_likes = InstagramPost.objects.aggregate(avg=Avg('likes'))['avg'] or 0
    gis_avg_rating = GISReview.objects.aggregate(avg=Avg('rating'))['avg'] or 0

    best_post_type = (
        InstagramPost.objects
        .values('post_type')
        .annotate(avg_likes=Avg('likes'))
        .order_by('-avg_likes')
        .first()
    )

    context = {
        'ig_negative_topics': list(ig_negative_topics),
        'gis_negative_topics': list(gis_negative_topics),
        'gis_unreplied': gis_unreplied,
        'ig_avg_likes': round(ig_avg_likes),
        'gis_avg_rating': round(gis_avg_rating, 1),
        'best_post_type': best_post_type,
    }
    return render(request, 'recommendations.html', context)
