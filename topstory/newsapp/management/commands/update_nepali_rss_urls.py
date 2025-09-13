from django.core.management.base import BaseCommand
from newsapp.models import NewsSource


class Command(BaseCommand):
    help = 'Update RSS feed URLs for Nepali news sources with working URLs'

    def handle(self, *args, **options):
        # Updated RSS feed URLs based on research
        updated_urls = {
            'onlinekhabar': 'https://english.onlinekhabar.com/feed',
            'bbc-news-nepali': 'http://www.bbc.co.uk/nepali.xml',
            'kantipur': 'https://ekantipur.com/rss',
            'nagarik-news': 'https://nagariknews.nagariknetwork.com/rss',
            'my-republica': 'https://myrepublica.nagariknetwork.com/rss',
            'himalayan-times': 'https://thehimalayantimes.com/feed/',
            'nepali-times': 'https://www.nepalitimes.com/feed/',
            'setopati': 'https://www.setopati.com/rss',
            'annapurna-post': 'https://www.annapurnapost.com/feed',
            'kathmandu-tribune': 'https://kathmandutribune.com/feed/',
        }

        updated_count = 0
        for slug, new_url in updated_urls.items():
            try:
                source = NewsSource.objects.get(slug=slug)
                old_url = source.rss_feed_url
                source.rss_feed_url = new_url
                source.save()
                self.stdout.write(
                    self.style.SUCCESS(f"Updated {source.name}: {old_url} -> {new_url}")
                )
                updated_count += 1
            except NewsSource.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f"Source with slug '{slug}' not found")
                )

        self.stdout.write(
            self.style.SUCCESS(f"Successfully updated {updated_count} RSS feed URLs")
        )
