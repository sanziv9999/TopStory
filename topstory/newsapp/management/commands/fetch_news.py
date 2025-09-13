from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from newsapp.services import NewsFetcher
from newsapp.models import NewsSource
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Fetch news articles from all configured RSS feeds'

    def add_arguments(self, parser):
        parser.add_argument(
            '--source',
            type=str,
            help='Fetch news from a specific source (by slug)',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force fetch even if recently fetched',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Enable verbose output',
        )

    def handle(self, *args, **options):
        if options['verbose']:
            logging.basicConfig(level=logging.INFO)
        
        fetcher = NewsFetcher()
        
        if options['source']:
            # Fetch from specific source
            try:
                source = NewsSource.objects.get(slug=options['source'])
                if not source.is_active:
                    raise CommandError(f"Source '{source.name}' is not active")
                
                self.stdout.write(f"Fetching news from {source.name}...")
                articles_added = fetcher.fetch_source_news(source)
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Successfully fetched {articles_added} new articles from {source.name}"
                    )
                )
            except NewsSource.DoesNotExist:
                raise CommandError(f"Source with slug '{options['source']}' not found")
        else:
            # Fetch from all active sources
            self.stdout.write("Fetching news from all active sources...")
            results = fetcher.fetch_all_sources()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f"Fetch completed: {results['success']} sources successful, "
                    f"{results['failed']} sources failed, "
                    f"{results['articles_added']} new articles added"
                )
            )
            
            if results['failed'] > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f"{results['failed']} sources failed to fetch. Check logs for details."
                    )
                )
