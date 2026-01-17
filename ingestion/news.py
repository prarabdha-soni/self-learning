"""
News Ingestion - Collect news articles from various sources
"""

import os
import feedparser
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from datetime import datetime
from memory.schemas.memory import Memory, MemoryType, MemoryMetadata


class NewsIngester:
    """
    Ingests news articles from RSS feeds and news APIs
    """
    
    def __init__(self):
        self.news_api_key = os.getenv("NEWS_API_KEY")
        self.rss_feeds = [
            "https://feeds.bbci.co.uk/news/rss.xml",
            "https://rss.cnn.com/rss/edition.rss",
            "https://feeds.reuters.com/reuters/topNews",
            "https://www.theguardian.com/world/rss"
        ]
    
    def fetch_from_rss(self, feed_url: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch news articles from RSS feed
        
        Args:
            feed_url: RSS feed URL
            limit: Maximum number of articles to fetch
            
        Returns:
            List of news articles
        """
        try:
            feed = feedparser.parse(feed_url)
            articles = []
            
            for entry in feed.entries[:limit]:
                article = {
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "description": entry.get("description", ""),
                    "published": entry.get("published", ""),
                    "source": feed.feed.get("title", "Unknown")
                }
                articles.append(article)
            
            return articles
        except Exception as e:
            print(f"Error fetching RSS feed {feed_url}: {e}")
            return []
    
    def fetch_from_news_api(self, query: str = "technology", limit: int = 10) -> List[Dict[str, Any]]:
        """
        Fetch news from NewsAPI
        
        Args:
            query: Search query
            limit: Maximum number of articles
            
        Returns:
            List of news articles
        """
        if not self.news_api_key:
            return []
        
        try:
            url = "https://newsapi.org/v2/everything"
            params = {
                "q": query,
                "apiKey": self.news_api_key,
                "pageSize": limit,
                "sortBy": "publishedAt"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            articles = []
            for article in data.get("articles", [])[:limit]:
                articles.append({
                    "title": article.get("title", ""),
                    "link": article.get("url", ""),
                    "description": article.get("description", ""),
                    "published": article.get("publishedAt", ""),
                    "source": article.get("source", {}).get("name", "Unknown")
                })
            
            return articles
        except Exception as e:
            print(f"Error fetching from NewsAPI: {e}")
            return []
    
    def extract_full_text(self, url: str) -> str:
        """
        Extract full text from article URL
        
        Args:
            url: Article URL
            
        Returns:
            Extracted text content
        """
        try:
            response = requests.get(url, timeout=10, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, "html.parser")
            
            for script in soup(["script", "style"]):
                script.decompose()
            
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = " ".join(chunk for chunk in chunks if chunk)
            
            return text[:5000]
        except Exception as e:
            print(f"Error extracting text from {url}: {e}")
            return ""
    
    def ingest(self, topics: List[str] = None, limit_per_topic: int = 5) -> List[Memory]:
        """
        Ingest news articles and convert to Memory objects
        
        Args:
            topics: List of topics to search for
            limit_per_topic: Number of articles per topic
            
        Returns:
            List of Memory objects
        """
        topics = topics or ["technology", "AI", "science"]
        memories = []
        
        for feed_url in self.rss_feeds:
            articles = self.fetch_from_rss(feed_url, limit=limit_per_topic)
            for article in articles:
                content = f"{article['title']}\n\n{article['description']}"
                if article.get("link"):
                    full_text = self.extract_full_text(article["link"])
                    if full_text:
                        content += f"\n\n{full_text}"
                
                memory = Memory(
                    content=content,
                    memory_type=MemoryType.EVENT,
                    metadata=MemoryMetadata(
                        source="news",
                        tags=["news", article.get("source", "unknown").lower()],
                        additional_data={
                            "url": article.get("link", ""),
                            "published": article.get("published", ""),
                            "title": article.get("title", "")
                        }
                    )
                )
                memories.append(memory)
        
        for topic in topics:
            articles = self.fetch_from_news_api(topic, limit=limit_per_topic)
            for article in articles:
                content = f"{article['title']}\n\n{article['description']}"
                
                memory = Memory(
                    content=content,
                    memory_type=MemoryType.EVENT,
                    metadata=MemoryMetadata(
                        source="news_api",
                        tags=["news", topic.lower()],
                        additional_data={
                            "url": article.get("link", ""),
                            "published": article.get("published", ""),
                            "title": article.get("title", "")
                        }
                    )
                )
                memories.append(memory)
        
        return memories
