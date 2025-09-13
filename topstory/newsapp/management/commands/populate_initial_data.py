from django.core.management.base import BaseCommand
from newsapp.models import Category, NewsSource


class Command(BaseCommand):
    help = 'Populate initial categories and news sources'

    def handle(self, *args, **options):
        # Create categories
        categories_data = [
            {
                'name': 'Technology',
                'slug': 'technology',
                'description': 'Latest technology news, gadgets, and innovations',
                'color': '#3B82F6',
                'is_active': True
            },
            {
                'name': 'Sports',
                'slug': 'sports',
                'description': 'Sports news, scores, and updates',
                'color': '#10B981',
                'is_active': True
            },
            {
                'name': 'Politics',
                'slug': 'politics',
                'description': 'Political news and analysis',
                'color': '#EF4444',
                'is_active': True
            },
            {
                'name': 'Entertainment',
                'slug': 'entertainment',
                'description': 'Entertainment news, movies, music, and celebrities',
                'color': '#8B5CF6',
                'is_active': True
            },
            {
                'name': 'Business',
                'slug': 'business',
                'description': 'Business news, finance, and economy',
                'color': '#F59E0B',
                'is_active': True
            },
            {
                'name': 'Health',
                'slug': 'health',
                'description': 'Health news, medical research, and wellness',
                'color': '#06B6D4',
                'is_active': True
            },
            {
                'name': 'World',
                'slug': 'world',
                'description': 'International news and global events',
                'color': '#84CC16',
                'is_active': True
            },
            {
                'name': 'Nepal',
                'slug': 'nepal',
                'description': 'Nepali news and local events',
                'color': '#DC2626',
                'is_active': True
            },
            {
                'name': 'Economics',
                'slug': 'economics',
                'description': 'Economic news, market analysis, and financial trends',
                'color': '#059669',
                'is_active': True
            },
        ]

        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created category: {category.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Category already exists: {category.name}')
                )

        # Create news sources
        sources_data = [
            {
                'name': 'BBC News',
                'slug': 'bbc-news',
                'website_url': 'https://www.bbc.com/news',
                'rss_feed_url': 'http://feeds.bbci.co.uk/news/rss.xml',
                'description': 'Breaking news, analysis and features from the BBC',
                'language': 'en',
                'country': 'UK',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'CNN',
                'slug': 'cnn',
                'website_url': 'https://www.cnn.com',
                'rss_feed_url': 'http://rss.cnn.com/rss/edition.rss',
                'description': 'CNN Breaking News, Latest News and Videos',
                'language': 'en',
                'country': 'US',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'Reuters',
                'slug': 'reuters',
                'website_url': 'https://www.reuters.com',
                'rss_feed_url': 'https://feeds.reuters.com/reuters/topNews',
                'description': 'Reuters Top News',
                'language': 'en',
                'country': 'US',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'TechCrunch',
                'slug': 'techcrunch',
                'website_url': 'https://techcrunch.com',
                'rss_feed_url': 'https://techcrunch.com/feed/',
                'description': 'Technology news and startup information',
                'language': 'en',
                'country': 'US',
                'is_active': True,
                'fetch_interval': 60
            },
            {
                'name': 'ESPN',
                'slug': 'espn',
                'website_url': 'https://www.espn.com',
                'rss_feed_url': 'https://www.espn.com/espn/rss/news',
                'description': 'ESPN Sports News',
                'language': 'en',
                'country': 'US',
                'is_active': True,
                'fetch_interval': 60
            },
            {
                'name': 'Onlinekhabar',
                'slug': 'onlinekhabar',
                'website_url': 'https://www.onlinekhabar.com',
                'rss_feed_url': 'https://www.onlinekhabar.com/feed',
                'description': 'Onlinekhabar - Nepali News Portal',
                'language': 'ne',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'Setopati',
                'slug': 'setopati',
                'website_url': 'https://www.setopati.com',
                'rss_feed_url': 'https://www.setopati.com/rss',
                'description': 'Setopati - Nepali News',
                'language': 'ne',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'Nagarik News',
                'slug': 'nagarik-news',
                'website_url': 'https://nagariknews.nagariknetwork.com',
                'rss_feed_url': 'https://nagariknews.nagariknetwork.com/rss',
                'description': 'Nagarik News - Nepali News Portal',
                'language': 'ne',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'The Himalayan Times',
                'slug': 'himalayan-times',
                'website_url': 'https://thehimalayantimes.com',
                'rss_feed_url': 'https://thehimalayantimes.com/feed/',
                'description': 'The Himalayan Times - English News from Nepal',
                'language': 'en',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'My Republica',
                'slug': 'my-republica',
                'website_url': 'https://myrepublica.nagariknetwork.com',
                'rss_feed_url': 'https://myrepublica.nagariknetwork.com/rss',
                'description': 'My Republica - English News from Nepal',
                'language': 'en',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 30
            }
        ]

        for source_data in sources_data:
            source, created = NewsSource.objects.get_or_create(
                slug=source_data['slug'],
                defaults=source_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created news source: {source.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'News source already exists: {source.name}')
                )

        self.stdout.write(
            self.style.SUCCESS('Successfully populated initial data!')
        )
