from django.core.management.base import BaseCommand
import feedparser
import requests


class Command(BaseCommand):
    help = 'Test different RSS feed URLs for The Himalayan Times'

    def handle(self, *args, **options):
        # Test different RSS feed URLs for The Himalayan Times
        test_urls = [
            'https://thehimalayantimes.com/feed/',
            'https://thehimalayantimes.com/category/nepal/feed/',
            'https://thehimalayantimes.com/rss/',
            'https://thehimalayantimes.com/feed',
            'https://www.thehimalayantimes.com/feed/',
            'https://www.thehimalayantimes.com/rss/',
        ]

        working_feeds = []
        
        for url in test_urls:
            self.stdout.write(f"\nTesting: {url}")
            try:
                # Test if URL is accessible
                response = requests.get(url, timeout=10)
                self.stdout.write(f"Status: {response.status_code}")
                
                if response.status_code == 200:
                    # Test RSS parsing
                    feed = feedparser.parse(url)
                    if feed.bozo:
                        self.stdout.write(f"⚠ RSS parsing warning: {feed.bozo_exception}")
                    
                    if hasattr(feed, 'entries') and feed.entries:
                        self.stdout.write(f"✓ Found {len(feed.entries)} entries")
                        working_feeds.append((url, len(feed.entries)))
                        
                        # Show first entry title
                        if feed.entries:
                            first_title = feed.entries[0].get('title', 'No title')
                            self.stdout.write(f"  First entry: {first_title[:80]}...")
                    else:
                        self.stdout.write("✗ No entries found in RSS feed")
                else:
                    self.stdout.write(f"✗ URL not accessible")
                    
            except requests.exceptions.RequestException as e:
                self.stdout.write(f"✗ Connection error: {str(e)}")
            except Exception as e:
                self.stdout.write(f"✗ Error: {str(e)}")

        # Summary
        self.stdout.write(f"\n{'='*60}")
        self.stdout.write("HIMALAYAN TIMES RSS FEEDS SUMMARY:")
        self.stdout.write(f"{'='*60}")
        
        if working_feeds:
            for url, count in working_feeds:
                self.stdout.write(f"✓ {url}: {count} entries")
        else:
            self.stdout.write("No working RSS feeds found for The Himalayan Times!")
