from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q, Count
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView
from django.db.models import F

from .models import Article, Category, NewsSource
from .services import NewsFetcher


class HomeView(ListView):
    """Homepage view showing latest news articles"""
    model = Article
    template_name = 'newsapp/home.html'
    context_object_name = 'articles'
    paginate_by = 20
    
    def get_queryset(self):
        return Article.objects.filter(
            is_active=True
        ).select_related('source', 'category').order_by('-published_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get featured articles
        context['featured_articles'] = Article.objects.filter(
            is_active=True,
            is_featured=True
        ).select_related('source', 'category').order_by('-published_date')[:5]
        
        # Get categories with article counts
        context['categories'] = Category.objects.filter(
            is_active=True
        ).annotate(
            article_count=Count('articles', filter=Q(articles__is_active=True))
        ).order_by('name')
        
        # Get latest articles by category
        context['latest_by_category'] = {}
        for category in context['categories'][:6]:  # Top 6 categories
            context['latest_by_category'][category] = Article.objects.filter(
                is_active=True,
                category=category
            ).select_related('source').order_by('-published_date')[:3]
        
        # Get news sources
        context['sources'] = NewsSource.objects.filter(is_active=True).order_by('name')
        
        return context


class ArticleDetailView(DetailView):
    """Detail view for individual articles"""
    model = Article
    template_name = 'newsapp/article_detail.html'
    context_object_name = 'article'
    slug_field = 'slug'
    
    def get_queryset(self):
        return Article.objects.filter(is_active=True).select_related('source', 'category')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        article = self.get_object()
        
        # Increment view count
        article.increment_view_count()
        
        # Get related articles (same category, excluding current)
        if article.category:
            context['related_articles'] = Article.objects.filter(
                is_active=True,
                category=article.category
            ).exclude(id=article.id).select_related('source').order_by('-published_date')[:5]
        
        # Get articles from same source
        context['same_source_articles'] = Article.objects.filter(
            is_active=True,
            source=article.source
        ).exclude(id=article.id).select_related('category').order_by('-published_date')[:5]
        
        return context


class CategoryView(ListView):
    """View for articles by category"""
    model = Article
    template_name = 'newsapp/category.html'
    context_object_name = 'articles'
    paginate_by = 20
    
    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'], is_active=True)
        return Article.objects.filter(
            is_active=True,
            category=self.category
        ).select_related('source', 'category').order_by('-published_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        
        # Get all categories for navigation
        context['categories'] = Category.objects.filter(
            is_active=True
        ).annotate(
            article_count=Count('articles', filter=Q(articles__is_active=True))
        ).order_by('name')
        
        return context


class SourceView(ListView):
    """View for articles by news source"""
    model = Article
    template_name = 'newsapp/source.html'
    context_object_name = 'articles'
    paginate_by = 20
    
    def get_queryset(self):
        self.source = get_object_or_404(NewsSource, slug=self.kwargs['slug'], is_active=True)
        return Article.objects.filter(
            is_active=True,
            source=self.source
        ).select_related('source', 'category').order_by('-published_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['source'] = self.source
        
        # Get all sources for navigation
        context['sources'] = NewsSource.objects.filter(is_active=True).order_by('name')
        
        return context


class SearchView(ListView):
    """Search view for articles"""
    model = Article
    template_name = 'newsapp/search.html'
    context_object_name = 'articles'
    paginate_by = 20
    
    def get_queryset(self):
        query = self.request.GET.get('q', '').strip()
        if not query:
            return Article.objects.none()
        
        # Search in title, summary, and tags using MySQL LIKE queries
        return Article.objects.filter(
            is_active=True
        ).filter(
            Q(title__icontains=query) | 
            Q(summary__icontains=query) | 
            Q(tags__icontains=query)
        ).select_related('source', 'category').order_by('-published_date')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['query'] = self.request.GET.get('q', '')
        return context


@require_http_methods(["GET"])
def api_latest_articles(request):
    """API endpoint for latest articles (for AJAX requests)"""
    limit = min(int(request.GET.get('limit', 10)), 50)  # Max 50 articles
    category_slug = request.GET.get('category')
    
    queryset = Article.objects.filter(is_active=True).select_related('source', 'category')
    
    if category_slug:
        queryset = queryset.filter(category__slug=category_slug)
    
    articles = queryset.order_by('-published_date')[:limit]
    
    data = {
        'articles': [
            {
                'id': article.id,
                'title': article.title,
                'slug': article.slug,
                'summary': article.summary[:200] + '...' if len(article.summary) > 200 else article.summary,
                'url': article.get_absolute_url(),
                'source': article.source.name,
                'category': article.category.name if article.category else None,
                'published_date': article.published_date.isoformat(),
                'time_since_published': article.time_since_published,
                'image_url': article.image_url,
                'view_count': article.view_count,
            }
            for article in articles
        ]
    }
    
    return JsonResponse(data)


@require_http_methods(["GET"])
def api_categories(request):
    """API endpoint for categories with article counts"""
    categories = Category.objects.filter(
        is_active=True
    ).annotate(
        article_count=Count('articles', filter=Q(articles__is_active=True))
    ).order_by('name')
    
    data = {
        'categories': [
            {
                'id': category.id,
                'name': category.name,
                'slug': category.slug,
                'color': category.color,
                'article_count': category.article_count,
            }
            for category in categories
        ]
    }
    
    return JsonResponse(data)


@require_http_methods(["POST"])
def fetch_news_now(request):
    """Trigger immediate news fetch (admin only)"""
    if not request.user.is_staff:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    try:
        fetcher = NewsFetcher()
        results = fetcher.fetch_all_sources()
        
        return JsonResponse({
            'success': True,
            'message': f"Fetched {results['articles_added']} new articles from {results['success']} sources",
            'results': results
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def about_view(request):
    """About page view"""
    return render(request, 'newsapp/about.html', {
        'sources_count': NewsSource.objects.filter(is_active=True).count(),
        'articles_count': Article.objects.filter(is_active=True).count(),
        'categories_count': Category.objects.filter(is_active=True).count(),
    })