from django.core.management.base import BaseCommand
from newsapp.models import Article


class Command(BaseCommand):
    help = 'Verify all articles have valid slugs'

    def handle(self, *args, **options):
        total_articles = Article.objects.count()
        empty_slugs = Article.objects.filter(slug='').count()
        
        self.stdout.write(f"Total articles: {total_articles}")
        self.stdout.write(f"Articles with empty slugs: {empty_slugs}")
        
        if empty_slugs == 0:
            self.stdout.write(
                self.style.SUCCESS("✅ All articles have valid slugs!")
            )
        else:
            self.stdout.write(
                self.style.ERROR("❌ Found articles with empty slugs!")
            )
            
        # Check for duplicate slugs
        from django.db.models import Count
        duplicate_slugs = Article.objects.values('slug').annotate(
            count=Count('slug')
        ).filter(count__gt=1)
        
        if duplicate_slugs.exists():
            self.stdout.write(
                self.style.WARNING(f"⚠️  Found {duplicate_slugs.count()} duplicate slugs")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("✅ No duplicate slugs found!")
            )
