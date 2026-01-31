"""
RSS News Fetcher Module
Fetches live cybersecurity news from multiple RSS feeds
Returns normalized article data
"""

import feedparser
from typing import List, Dict
from datetime import datetime


class NewsFetcher:
    """Fetches and normalizes cybersecurity news from RSS feeds"""
    
    FEEDS = [
        "https://feeds.feedburner.com/TheHackersNews",
        "https://www.bleepingcomputer.com/feed/"
    ]
    
    def __init__(self, max_articles: int = 15):
        """
        Initialize fetcher with article limit
        
        Args:
            max_articles: Maximum number of articles to fetch per source
        """
        self.max_articles = max_articles
    
    def fetch_all(self) -> List[Dict[str, str]]:
        """
        Fetch articles from all configured RSS feeds
        
        Returns:
            List of normalized article dictionaries
        """
        articles = []
        
        for feed_url in self.FEEDS:
            try:
                feed_articles = self._fetch_single_feed(feed_url)
                articles.extend(feed_articles)
            except Exception as e:
                print(f"Error fetching {feed_url}: {str(e)}")
                continue
        
        return articles[:self.max_articles]
    
    def _fetch_single_feed(self, feed_url: str) -> List[Dict[str, str]]:
        """
        Fetch and parse a single RSS feed
        
        Args:
            feed_url: URL of the RSS feed
            
        Returns:
            List of normalized articles from this feed
        """
        feed = feedparser.parse(feed_url)
        articles = []
        
        source_name = feed.feed.get('title', 'Unknown Source')
        
        for entry in feed.entries[:self.max_articles]:
            article = {
                'title': entry.get('title', 'No Title'),
                'summary': entry.get('summary', entry.get('description', 'No summary available')),
                'link': entry.get('link', ''),
                'source': source_name,
                'published': entry.get('published', str(datetime.now()))
            }
            articles.append(article)
        
        return articles
    
    def get_article_text(self, article: Dict[str, str]) -> str:
        """
        Combine title and summary for model evaluation
        
        Args:
            article: Article dictionary
            
        Returns:
            Combined text for classification
        """
        return f"{article['title']}. {article['summary']}"
