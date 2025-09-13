from django.core.management.base import BaseCommand
from newsapp.models import NewsSource


class Command(BaseCommand):
    help = 'Update The Himalayan Times RSS feed URL'

    def handle(self, *args, **options):
        try:
            source = NewsSource.objects.get(slug='himalayan-times')
            
            # Try the RSS URL that returns 200 status
            new_url = 'https://thehimalayantimes.com/rss/'
            old_url = source.rss_feed_url
            
            source.rss_feed_url = new_url
            source.save()
            
            self.stdout.write(
                self.style.SUCCESS(f"Updated The Himalayan Times RSS URL:")
            )
            self.stdout.write(f"  Old: {old_url}")
            self.stdout.write(f"  New: {new_url}")
            
        except NewsSource.DoesNotExist:
            self.stdout.write(
                self.style.ERROR("The Himalayan Times source not found!")
            )
