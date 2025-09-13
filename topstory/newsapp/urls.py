from django.urls import path
from . import views

app_name = 'newsapp'

urlpatterns = [
    # Main pages
    path('', views.HomeView.as_view(), name='home'),
    path('about/', views.about_view, name='about'),
    
    # Article pages
    path('article/<slug:slug>/', views.ArticleDetailView.as_view(), name='article_detail'),
    
    # Category pages
    path('category/<slug:slug>/', views.CategoryView.as_view(), name='category'),
    
    # Source pages
    path('source/<slug:slug>/', views.SourceView.as_view(), name='source'),
    
    # Search
    path('search/', views.SearchView.as_view(), name='search'),
    
    # API endpoints
    path('api/latest-articles/', views.api_latest_articles, name='api_latest_articles'),
    path('api/categories/', views.api_categories, name='api_categories'),
    path('api/fetch-news/', views.fetch_news_now, name='fetch_news_now'),
]
