from django.db import models
from django.utils import timezone
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError


class Category(models.Model):
    """News categories like Technology, Sports, Politics, Entertainment, etc."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#3B82F6', help_text='Hex color code')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class NewsSource(models.Model):
    """News sources like BBC, CNN, Reuters, etc."""
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    website_url = models.URLField(validators=[URLValidator()])
    rss_feed_url = models.URLField(validators=[URLValidator()])
    description = models.TextField(blank=True)
    language = models.CharField(max_length=10, default='en', help_text='Language code (en, ne, etc.)')
    country = models.CharField(max_length=100, default='US')
    is_active = models.BooleanField(default=True)
    last_fetched = models.DateTimeField(null=True, blank=True)
    fetch_interval = models.IntegerField(default=30, help_text='Fetch interval in minutes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.rss_feed_url and not self.rss_feed_url.startswith(('http://', 'https://')):
            raise ValidationError({'rss_feed_url': 'RSS feed URL must start with http:// or https://'})


class Article(models.Model):
    """Individual news articles"""
    title = models.CharField(max_length=500)
    slug = models.SlugField(max_length=500, unique=True)
    summary = models.TextField()
    content = models.TextField(blank=True, help_text='Full article content if available')
    url = models.URLField(validators=[URLValidator()])
    image_url = models.URLField(blank=True, null=True, validators=[URLValidator()])
    author = models.CharField(max_length=200, blank=True)
    published_date = models.DateTimeField()
    fetched_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    
    # Relationships
    source = models.ForeignKey(NewsSource, on_delete=models.CASCADE, related_name='articles')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='articles')
    
    # Metadata
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)
    tags = models.CharField(max_length=500, blank=True, help_text='Comma-separated tags')

    class Meta:
        ordering = ['-published_date']
        indexes = [
            models.Index(fields=['-published_date']),
            models.Index(fields=['source', '-published_date']),
            models.Index(fields=['category', '-published_date']),
            models.Index(fields=['is_featured', '-published_date']),
        ]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.url and not self.url.startswith(('http://', 'https://')):
            raise ValidationError({'url': 'Article URL must start with http:// or https://'})

    def increment_view_count(self):
        """Increment the view count for this article"""
        self.view_count += 1
        self.save(update_fields=['view_count'])

    @property
    def time_since_published(self):
        """Return human-readable time since publication"""
        now = timezone.now()
        diff = now - self.published_date
        
        if diff.days > 0:
            return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours != 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
        else:
            return "Just now"

    @property
    def tag_list(self):
        """Return tags as a list"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []



class NewsSourceCategory(models.Model):
    """Many-to-many relationship between news sources and categories"""
    source = models.ForeignKey(NewsSource, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    is_primary = models.BooleanField(default=False, help_text='Primary category for this source')

    class Meta:
        unique_together = ['source', 'category']
        verbose_name_plural = 'News Source Categories'

    def __str__(self):
        return f"{self.source.name} - {self.category.name}"