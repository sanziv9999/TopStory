from django.core.management.base import BaseCommand
from newsapp.models import NewsSource


class Command(BaseCommand):
    help = 'Update RSS feed URLs with working ones found during testing'

    def handle(self, *args, **options):
        # Working RSS feed URLs from testing
        working_urls = {
            'bbc-news-nepali': 'https://feeds.bbci.co.uk/nepali/rss.xml',
            'onlinekhabar': 'https://english.onlinekhabar.com/feed',
        }

        updated_count = 0
        for slug, new_url in working_urls.items():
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
            self.style.SUCCESS(f"Successfully updated {updated_count} RSS feed URLs with working ones")
        )
