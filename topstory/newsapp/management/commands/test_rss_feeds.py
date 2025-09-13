from django.core.management.base import BaseCommand
import feedparser
import requests


class Command(BaseCommand):
    help = 'Test RSS feed URLs to find working ones'

    def handle(self, *args, **options):
        # Test URLs for Nepali news sources
        test_urls = {
            'BBC Nepali (Alternative 1)': 'http://www.bbc.co.uk/nepali.xml',
            'BBC Nepali (Alternative 2)': 'https://feeds.bbci.co.uk/nepali/rss.xml',
            'Onlinekhabar (English)': 'https://english.onlinekhabar.com/feed',
            'Onlinekhabar (Nepali)': 'https://www.onlinekhabar.com/feed',
            'Kantipur': 'https://ekantipur.com/rss',
            'Nagarik News': 'https://nagariknews.nagariknetwork.com/rss',
            'My Republica': 'https://myrepublica.nagariknetwork.com/rss',
            'Himalayan Times': 'https://thehimalayantimes.com/feed/',
            'Nepali Times': 'https://www.nepalitimes.com/feed/',
            'Setopati': 'https://www.setopati.com/rss',
            'Annapurna Post': 'https://www.annapurnapost.com/feed',
        }

        working_feeds = []
        
        for name, url in test_urls.items():
            self.stdout.write(f"\nTesting {name}: {url}")
            try:
                # Test if URL is accessible
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    self.stdout.write(f"✓ URL accessible (Status: {response.status_code})")
                    
                    # Test RSS parsing
                    feed = feedparser.parse(url)
                    if feed.bozo:
                        self.stdout.write(f"⚠ RSS parsing warning: {feed.bozo_exception}")
                    
                    if hasattr(feed, 'entries') and feed.entries:
                        self.stdout.write(f"✓ Found {len(feed.entries)} entries")
                        working_feeds.append((name, url, len(feed.entries)))
                        
                        # Show first entry title
                        if feed.entries:
                            first_title = feed.entries[0].get('title', 'No title')
                            self.stdout.write(f"  First entry: {first_title[:80]}...")
                    else:
                        self.stdout.write("✗ No entries found in RSS feed")
                else:
                    self.stdout.write(f"✗ URL not accessible (Status: {response.status_code})")
                    
            except requests.exceptions.RequestException as e:
                self.stdout.write(f"✗ Connection error: {str(e)}")
            except Exception as e:
                self.stdout.write(f"✗ Error: {str(e)}")

        # Summary
        self.stdout.write(f"\n{'='*60}")
        self.stdout.write("WORKING RSS FEEDS SUMMARY:")
        self.stdout.write(f"{'='*60}")
        
        if working_feeds:
            for name, url, count in working_feeds:
                self.stdout.write(f"✓ {name}: {count} entries")
                self.stdout.write(f"  URL: {url}")
        else:
            self.stdout.write("No working RSS feeds found!")
