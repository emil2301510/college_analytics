from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', views.dashboard_view, name='dashboard'),
    path('instagram/', views.instagram_view, name='instagram'),
    path('gis/', views.gis_view, name='gis'),
    path('comparison/', views.comparison_view, name='comparison'),
    path('recommendations/', views.recommendations_view, name='recommendations'),
]
