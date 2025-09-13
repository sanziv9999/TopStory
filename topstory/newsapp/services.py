import feedparser
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from datetime import datetime, timezone
from django.utils import timezone as django_timezone
from django.utils.text import slugify
from django.db import transaction
from django.core.exceptions import ValidationError
import logging
import re
from typing import List, Dict, Optional

from .models import NewsSource, Article, Category

logger = logging.getLogger(__name__)


class NewsFetcher:
    """Service class for fetching and parsing news from RSS feeds"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def fetch_all_sources(self) -> Dict[str, int]:
        """Fetch news from all active sources"""
        results = {'success': 0, 'failed': 0, 'articles_added': 0}
        
        active_sources = NewsSource.objects.filter(is_active=True)
        
        for source in active_sources:
            try:
                articles_added = self.fetch_source_news(source)
                results['articles_added'] += articles_added
                results['success'] += 1
                logger.info(f"Successfully fetched {articles_added} articles from {source.name}")
            except Exception as e:
                results['failed'] += 1
                logger.error(f"Failed to fetch news from {source.name}: {str(e)}")
        
        return results

    def fetch_source_news(self, source: NewsSource) -> int:
        """Fetch news from a specific source"""
        try:
            logger.info(f"Fetching RSS feed from: {source.rss_feed_url}")
            
            # Parse RSS feed with timeout
            feed = feedparser.parse(source.rss_feed_url)
            
            if feed.bozo:
                logger.warning(f"RSS feed parsing warning for {source.name}: {feed.bozo_exception}")
            
            # Check if feed has entries
            if not hasattr(feed, 'entries') or not feed.entries:
                logger.warning(f"No entries found in RSS feed for {source.name}")
                return 0
            
            logger.info(f"Found {len(feed.entries)} entries in RSS feed for {source.name}")
            
            articles_added = 0
            
            with transaction.atomic():
                for i, entry in enumerate(feed.entries):
                    try:
                        logger.debug(f"Processing entry {i+1}/{len(feed.entries)} from {source.name}")
                        article = self._create_article_from_entry(entry, source)
                        if article:
                            articles_added += 1
                            logger.debug(f"Successfully created article: {article.title[:50]}...")
                        else:
                            logger.debug(f"Article creation returned None for entry {i+1}")
                    except Exception as e:
                        logger.error(f"Error creating article from entry {i+1}: {str(e)}")
                        continue
                
                # Update last_fetched timestamp
                source.last_fetched = django_timezone.now()
                source.save(update_fields=['last_fetched'])
            
            logger.info(f"Successfully processed {articles_added} new articles from {source.name}")
            return articles_added
            
        except Exception as e:
            logger.error(f"Error fetching RSS feed for {source.name}: {str(e)}")
            raise

    def _create_article_from_entry(self, entry, source: NewsSource) -> Optional[Article]:
        """Create an Article object from an RSS entry"""
        try:
            # Extract basic information
            title_raw = entry.get('title', '')
            if isinstance(title_raw, list) and title_raw:
                title_raw = title_raw[0]
            title = self._clean_text(title_raw)
            if not title:
                logger.debug("No title found in RSS entry")
                return None
            
            # Generate unique slug
            base_slug = slugify(str(title))
            if not base_slug:
                # Fallback for titles that don't generate valid slugs
                base_slug = f"article-{source.slug}"
            
            slug = base_slug
            counter = 1
            while Article.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            
            # Extract summary/description
            summary = self._extract_summary(entry)
            
            # Extract URL
            url_raw = entry.get('link', '')
            if isinstance(url_raw, list) and url_raw:
                url_raw = url_raw[0]
            url = str(url_raw) if url_raw else ''
            if not url:
                logger.debug("No URL found in RSS entry")
                return None
            
            # Extract published date
            published_date = self._extract_published_date(entry)
            
            # Extract author
            try:
                author = self._extract_author(entry)
            except Exception as e:
                logger.error(f"Error extracting author: {str(e)}")
                author = ''
            
            # Extract image URL
            try:
                image_url = self._extract_image_url(entry, source)
            except Exception as e:
                logger.error(f"Error extracting image URL: {str(e)}")
                image_url = ''
            
            # Extract content if available
            try:
                content = self._extract_content(entry)
            except Exception as e:
                logger.error(f"Error extracting content: {str(e)}")
                content = ''
            
            # Determine category based on source and content
            try:
                category = self._determine_category(source, title, summary)
            except Exception as e:
                logger.error(f"Error determining category: {str(e)}")
                category = None
            
            # Check if article already exists
            if Article.objects.filter(url=url).exists():
                return None
            
            # Create article
            try:
                tags = self._extract_tags(entry, title, summary)
                article = Article.objects.create(
                    title=title,
                    slug=slug,
                    summary=summary,
                    content=content,
                    url=url,
                    image_url=image_url,
                    author=author,
                    published_date=published_date,
                    source=source,
                    category=category,
                    tags=tags
                )
            except Exception as e:
                logger.error(f"Error creating Article object: {str(e)}")
                logger.error(f"Title: {title}")
                logger.error(f"Slug: {slug}")
                logger.error(f"Summary: {summary[:100]}...")
                logger.error(f"URL: {url}")
                raise
            
            return article
            
        except Exception as e:
            logger.error(f"Error creating article: {str(e)}")
            logger.error(f"Entry data: {entry}")
            return None

    def _clean_text(self, text) -> str:
        """Clean and normalize text"""
        if not text:
            return ''
        
        # Handle different input types
        if isinstance(text, list):
            if text:
                text = str(text[0])
            else:
                return ''
        elif not isinstance(text, str):
            text = str(text)
        
        try:
            # Remove HTML tags
            soup = BeautifulSoup(text, 'html.parser')
            text = soup.get_text()
            
            # Normalize whitespace
            text = re.sub(r'\s+', ' ', text).strip()
            
            return text
        except Exception as e:
            logger.error(f"Error cleaning text: {str(e)}")
            # Return the original text as string if cleaning fails
            return str(text).strip()

    def _extract_summary(self, entry) -> str:
        """Extract summary from RSS entry"""
        # Try different fields for summary
        summary_fields = ['summary', 'description', 'content']
        
        for field in summary_fields:
            if hasattr(entry, field) and entry[field]:
                field_value = entry[field]
                # Handle case where field_value might be a list
                if isinstance(field_value, list) and field_value:
                    field_value = field_value[0]
                elif isinstance(field_value, list):
                    continue
                
                summary = self._clean_text(str(field_value))
                if summary:
                    # Limit summary length
                    if len(summary) > 500:
                        summary = summary[:500] + '...'
                    return summary
        
        return ''

    def _extract_published_date(self, entry) -> datetime:
        """Extract published date from RSS entry"""
        # Try different date fields
        date_fields = ['published_parsed', 'updated_parsed', 'created_parsed']
        
        for field in date_fields:
            if hasattr(entry, field) and entry[field]:
                try:
                    # Convert struct_time to datetime
                    dt = datetime(*entry[field][:6], tzinfo=timezone.utc)
                    return django_timezone.make_aware(dt)
                except (ValueError, TypeError):
                    continue
        
        # Fallback to current time
        return django_timezone.now()

    def _extract_author(self, entry) -> str:
        """Extract author from RSS entry"""
        author_fields = ['author', 'author_detail', 'creator']
        
        for field in author_fields:
            if hasattr(entry, field):
                author = entry[field]
                if isinstance(author, dict) and 'name' in author:
                    return author['name']
                elif isinstance(author, str):
                    return author
        
        return ''

    def _extract_image_url(self, entry, source: NewsSource) -> str:
        """Extract image URL from RSS entry"""
        # Try different image fields
        image_fields = ['media_content', 'enclosures', 'image']
        
        for field in image_fields:
            if hasattr(entry, field):
                media = entry[field]
                if isinstance(media, list) and media:
                    for item in media:
                        if isinstance(item, dict):
                            # Check for image types
                            if item.get('type', '').startswith('image/'):
                                img_url = item.get('url', '')
                                if img_url and self._is_valid_image_url(img_url):
                                    return img_url
                            # Check for media:content
                            if 'url' in item and 'type' in item:
                                if item['type'].startswith('image/'):
                                    img_url = item['url']
                                    if img_url and self._is_valid_image_url(img_url):
                                        return img_url
        
        # Try to extract from content/summary
        content_fields = ['summary', 'description', 'content']
        for field in content_fields:
            if hasattr(entry, field) and entry[field]:
                soup = BeautifulSoup(entry[field], 'html.parser')
                img_tags = soup.find_all('img')
                for img_tag in img_tags:
                    if img_tag.get('src'):
                        img_url = img_tag['src']
                        # Make absolute URL if relative
                        if img_url.startswith('//'):
                            img_url = 'https:' + img_url
                        elif img_url.startswith('/'):
                            img_url = urljoin(source.website_url, img_url)
                        
                        if self._is_valid_image_url(img_url):
                            return img_url
        
        return ''
    
    def _is_valid_image_url(self, url: str) -> bool:
        """Check if the URL is a valid image URL"""
        if not url:
            return False
        
        # Check if it's a valid URL
        try:
            parsed = urlparse(url)
            if not parsed.scheme or not parsed.netloc:
                return False
        except:
            return False
        
        # Check for common image extensions
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg', '.bmp', '.tiff', '.tif', '.ico', '.avif', '.heic', '.heif']
        url_lower = url.lower()
        
        # Check if URL contains image extension
        for ext in image_extensions:
            if ext in url_lower:
                return True
        
        # Check if URL is from a known image service or CDN
        image_domains = [
            'imgur.com', 'flickr.com', 'unsplash.com', 'pexels.com', 'images.unsplash.com',
            'cdn.unsplash.com', 'images.pexels.com', 'pixabay.com', 'gettyimages.com',
            'shutterstock.com', 'istockphoto.com', 'alamy.com', 'dreamstime.com',
            'cloudinary.com', 'amazonaws.com', 'googleusercontent.com', 'fbcdn.net',
            'twimg.com', 'instagram.com', 'cdninstagram.com', 'media.licdn.com',
            'scontent.com', 'cdn.shopify.com', 'shopify.com', 'wordpress.com',
            'wp.com', 'gravatar.com', 'githubusercontent.com', 'gitlab.com',
            'bitbucket.org', 'dropbox.com', 'drive.google.com', 'onedrive.live.com',
            'microsoft.com', 'live.com', 'yahoo.com', 'bing.com', 'duckduckgo.com',
            'reddit.com', 'redd.it', 'imgflip.com', 'meme-generator.com',
            'giphy.com', 'tenor.com', 'media.giphy.com', 'media.tenor.com',
            'youtube.com', 'ytimg.com', 'vimeo.com', 'dailymotion.com',
            'news sites'
        ]
        
        for domain in image_domains:
            if domain in url_lower:
                return True
        
        # Check for common image path patterns
        image_patterns = [
            '/images/', '/img/', '/photos/', '/pics/', '/pictures/', '/media/',
            '/uploads/', '/assets/', '/static/', '/content/', '/files/',
            '/gallery/', '/thumbnails/', '/thumbs/', '/preview/', '/cache/',
            '/image/', '/photo/', '/pic/', '/picture/', '/upload/', '/asset/',
            '/file/', '/gallery/', '/thumbnail/', '/thumb/', '/preview/',
            '/cache/', '/resize/', '/crop/', '/scale/', '/transform/'
        ]
        
        for pattern in image_patterns:
            if pattern in url_lower:
                return True
        
        # Check for query parameters that might indicate images
        if any(param in url_lower for param in ['format=jpg', 'format=png', 'format=gif', 'format=webp', 'type=image', 'ext=jpg', 'ext=png']):
            return True
        
        return True

    def _extract_content(self, entry) -> str:
        """Extract full content from RSS entry"""
        content_fields = ['content', 'summary', 'description']
        
        for field in content_fields:
            if hasattr(entry, field) and entry[field]:
                field_value = entry[field]
                
                # Handle different content formats
                if isinstance(field_value, list) and field_value:
                    if isinstance(field_value[0], dict):
                        content = field_value[0].get('value', '')
                    else:
                        content = str(field_value[0])
                elif isinstance(field_value, list):
                    continue
                else:
                    content = str(field_value)
                
                if content:
                    # Clean HTML content
                    soup = BeautifulSoup(content, 'html.parser')
                    # Remove script and style elements
                    for script in soup(["script", "style"]):
                        script.decompose()
                    
                    return soup.get_text()
        
        return ''

    def _determine_category(self, source: NewsSource, title: str, summary: str) -> Optional[Category]:
        """Determine article category based on source and content"""
        # Category mapping based on source
        source_category_mapping = {
            'techcrunch': 'technology',
            'espn': 'sports',
            'onlinekhabar': 'nepal',
            'setopati': 'nepal',
            'nagarik-news': 'nepal',
            'himalayan-times': 'nepal',
            'my-republica': 'nepal',
            'nepali-times': 'nepal',
            'kantipur': 'nepal',
            'bbc-news-nepali': 'nepal',
            'kathmandu-tribune': 'nepal',
            'annapurna-post': 'nepal',
        }
        
        # Check source-based mapping first
        source_slug = source.slug.lower()
        if source_slug in source_category_mapping:
            try:
                return Category.objects.get(slug=source_category_mapping[source_slug])
            except Category.DoesNotExist:
                pass
        
        # Keyword-based categorization
        text_to_analyze = f"{title} {summary}".lower()
        
        category_keywords = {
            'technology': ['tech', 'software', 'ai', 'artificial intelligence', 'computer', 'internet', 'digital', 'app', 'startup'],
            'sports': ['sport', 'football', 'soccer', 'basketball', 'cricket', 'olympic', 'match', 'game', 'player'],
            'politics': ['politics', 'government', 'election', 'minister', 'parliament', 'political', 'vote', 'campaign'],
            'entertainment': ['movie', 'film', 'music', 'celebrity', 'entertainment', 'actor', 'singer', 'show', 'concert'],
            'business': ['business', 'company', 'corporate', 'investment', 'merger', 'acquisition'],
            'economics': ['economy', 'economic', 'finance', 'financial', 'market', 'stock', 'inflation', 'gdp', 'recession', 'monetary', 'fiscal', 'banking', 'currency', 'trade'],
            'health': ['health', 'medical', 'doctor', 'hospital', 'disease', 'medicine', 'treatment', 'covid', 'vaccine'],
            'nepal': ['nepal', 'nepali', 'kathmandu', 'pokhara', 'himalayan', 'nepalese'],
        }
        
        for category_slug, keywords in category_keywords.items():
            if any(keyword in text_to_analyze for keyword in keywords):
                try:
                    return Category.objects.get(slug=category_slug)
                except Category.DoesNotExist:
                    continue
        
        return None

    def _extract_tags(self, entry, title: str, summary: str) -> str:
        """Extract tags from RSS entry"""
        tags = []
        
        try:
            # Extract from entry tags
            if hasattr(entry, 'tags') and entry.tags:
                for tag in entry.tags:
                    if hasattr(tag, 'term'):
                        tags.append(str(tag.term))
                    elif isinstance(tag, str):
                        tags.append(tag)
            
            # Extract from categories
            if hasattr(entry, 'categories') and entry.categories:
                for category in entry.categories:
                    if isinstance(category, str):
                        tags.append(category)
                    else:
                        tags.append(str(category))
            
            # Clean and limit tags
            cleaned_tags = []
            for tag in tags:
                if isinstance(tag, str) and len(tag.strip()) > 0:
                    cleaned_tag = tag.strip().lower()
                    if cleaned_tag not in cleaned_tags and len(cleaned_tags) < 5:
                        cleaned_tags.append(cleaned_tag)
            
            return ', '.join(cleaned_tags)
        except Exception as e:
            logger.error(f"Error extracting tags: {str(e)}")
            return ''
