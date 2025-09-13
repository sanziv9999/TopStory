from django.core.management.base import BaseCommand
from django.utils.text import slugify
from newsapp.models import Article


class Command(BaseCommand):
    help = 'Fix articles with empty slugs'

    def handle(self, *args, **options):
        # Find articles with empty slugs
        empty_slugs = Article.objects.filter(slug='')
        self.stdout.write(f"Found {empty_slugs.count()} articles with empty slugs")
        
        fixed_count = 0
        for article in empty_slugs:
            self.stdout.write(f"Fixing article ID {article.id}: {article.title[:50]}...")
            
            # Generate slug from title
            base_slug = slugify(article.title)
            if not base_slug:
                base_slug = f"article-{article.id}"
            
            # Ensure unique slug
            slug = base_slug
            counter = 1
            while Article.objects.filter(slug=slug).exclude(id=article.id).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            
            # Update the article
            article.slug = slug
            article.save()
            fixed_count += 1
            
            self.stdout.write(f"  -> Updated slug to: {slug}")
        
        self.stdout.write(
            self.style.SUCCESS(f"Successfully fixed {fixed_count} articles with empty slugs")
        )
