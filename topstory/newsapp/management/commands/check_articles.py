from django.core.management.base import BaseCommand
from newsapp.models import Article, NewsSource


class Command(BaseCommand):
    help = 'Check articles in the database'

    def handle(self, *args, **options):
        total_articles = Article.objects.count()
        self.stdout.write(f"Total articles in database: {total_articles}")
        
        if total_articles > 0:
            self.stdout.write("\nRecent articles:")
            for article in Article.objects.all()[:10]:
                self.stdout.write(f"- {article.title[:80]}... ({article.source.name})")
        
        # Check Nepali sources
        nepali_sources = NewsSource.objects.filter(country='Nepal')
        self.stdout.write(f"\nNepali news sources: {nepali_sources.count()}")
        for source in nepali_sources:
            article_count = Article.objects.filter(source=source).count()
            self.stdout.write(f"- {source.name}: {article_count} articles")
