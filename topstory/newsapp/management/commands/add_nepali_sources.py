from django.core.management.base import BaseCommand
from newsapp.models import NewsSource


class Command(BaseCommand):
    help = 'Add additional Nepali news sources to the database'

    def handle(self, *args, **options):
        # List of additional Nepali news sources
        nepali_sources = [
            {
                'name': 'Nepali Times',
                'slug': 'nepali-times',
                'website_url': 'https://www.nepalitimes.com',
                'rss_feed_url': 'https://www.nepalitimes.com/feed/',
                'description': 'Nepali Times - English News from Nepal',
                'language': 'en',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 60
            },
            {
                'name': 'Kantipur',
                'slug': 'kantipur',
                'website_url': 'https://ekantipur.com',
                'rss_feed_url': 'https://ekantipur.com/rss',
                'description': 'Kantipur - Nepali News Portal',
                'language': 'ne',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'BBC News Nepali',
                'slug': 'bbc-news-nepali',
                'website_url': 'https://www.bbc.com/nepali',
                'rss_feed_url': 'https://feeds.bbci.co.uk/nepali/rss.xml',
                'description': 'BBC News in Nepali',
                'language': 'ne',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 30
            },
            {
                'name': 'Kathmandu Tribune',
                'slug': 'kathmandu-tribune',
                'website_url': 'https://kathmandutribune.com',
                'rss_feed_url': 'https://kathmandutribune.com/feed/',
                'description': 'Kathmandu Tribune - English News from Nepal',
                'language': 'en',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 60
            },
            {
                'name': 'Annapurna Post',
                'slug': 'annapurna-post',
                'website_url': 'https://www.annapurnapost.com',
                'rss_feed_url': 'https://www.annapurnapost.com/feed',
                'description': 'Annapurna Post - Nepali News',
                'language': 'ne',
                'country': 'Nepal',
                'is_active': True,
                'fetch_interval': 30
            }
        ]

        added_count = 0
        for source_data in nepali_sources:
            source, created = NewsSource.objects.get_or_create(
                slug=source_data['slug'],
                defaults=source_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f"Added new source: {source.name}")
                )
                added_count += 1
            else:
                self.stdout.write(
                    self.style.WARNING(f"Source already exists: {source.name}")
                )

        self.stdout.write(
            self.style.SUCCESS(f"Successfully added {added_count} new Nepali news sources")
        )
