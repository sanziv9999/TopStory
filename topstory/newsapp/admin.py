from django.contrib import admin
from django.utils.html import format_html
from .models import Category, NewsSource, Article, NewsSourceCategory


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'color_display', 'is_active', 'article_count', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['created_at', 'updated_at']

    def color_display(self, obj):
        return format_html(
            '<span style="color: {}; font-weight: bold;">●</span> {}',
            obj.color,
            obj.color
        )
    color_display.short_description = 'Color'

    def article_count(self, obj):
        return obj.articles.count()
    article_count.short_description = 'Articles'


@admin.register(NewsSource)
class NewsSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'website_url', 'language', 'country', 'is_active', 'last_fetched', 'article_count']
    list_filter = ['is_active', 'language', 'country', 'created_at']
    search_fields = ['name', 'description', 'website_url']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['last_fetched', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'description', 'website_url')
        }),
        ('RSS Configuration', {
            'fields': ('rss_feed_url', 'fetch_interval', 'last_fetched')
        }),
        ('Localization', {
            'fields': ('language', 'country')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def article_count(self, obj):
        return obj.articles.count()
    article_count.short_description = 'Articles'


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'source', 'category', 'published_date', 'is_featured', 'is_active', 'view_count']
    list_filter = ['is_featured', 'is_active', 'source', 'category', 'published_date', 'fetched_date']
    search_fields = ['title', 'summary', 'author', 'tags']
    readonly_fields = ['fetched_date', 'updated_date', 'view_count', 'time_since_published']
    date_hierarchy = 'published_date'
    list_per_page = 50
    
    fieldsets = (
        ('Article Content', {
            'fields': ('title', 'slug', 'summary', 'content', 'url', 'image_url', 'author')
        }),
        ('Relationships', {
            'fields': ('source', 'category')
        }),
        ('Metadata', {
            'fields': ('tags', 'is_featured', 'is_active')
        }),
        ('Statistics', {
            'fields': ('view_count', 'time_since_published'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('published_date', 'fetched_date', 'updated_date'),
            'classes': ('collapse',)
        }),
    )

    def time_since_published(self, obj):
        return obj.time_since_published
    time_since_published.short_description = 'Time Since Published'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('source', 'category')


@admin.register(NewsSourceCategory)
class NewsSourceCategoryAdmin(admin.ModelAdmin):
    list_display = ['source', 'category', 'is_primary']
    list_filter = ['is_primary', 'category', 'source']
    search_fields = ['source__name', 'category__name']