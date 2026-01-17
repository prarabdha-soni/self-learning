"""
Google Trends Ingestion - Collect trending topics and search data
"""

import os
from typing import List, Dict, Any
from datetime import datetime, timedelta
import requests
from memory.schemas.memory import Memory, MemoryType, MemoryMetadata


class GoogleTrendsIngester:
    """
    Ingests trending topics from Google Trends
    Note: This is a simplified implementation. For production, use pytrends library
    """
    
    def __init__(self):
        self.base_url = "https://trends.google.com/trends/api"
    
    def fetch_trending_searches(self, geo: str = "US", limit: int = 20) -> List[Dict[str, Any]]:
        """
        Fetch trending searches from Google Trends
        
        Args:
            geo: Geographic location code
            limit: Maximum number of trends
            
        Returns:
            List of trending searches
        """
        try:
            url = f"{self.base_url}/dailytrends"
            params = {
                "geo": geo,
                "ns": 15
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            trends = []
            
            if "default" in data and "trendingSearchesDays" in data["default"]:
                for day_data in data["default"]["trendingSearchesDays"][:1]:
                    for search in day_data.get("trendingSearches", [])[:limit]:
                        trends.append({
                            "title": search.get("title", {}).get("query", ""),
                            "formattedTraffic": search.get("formattedTraffic", ""),
                            "articles": [
                                {
                                    "title": article.get("title", ""),
                                    "url": article.get("url", ""),
                                    "source": article.get("source", "")
                                }
                                for article in search.get("articles", [])[:3]
                            ]
                        })
            
            return trends
        except Exception as e:
            print(f"Error fetching Google Trends: {e}")
            return []
    
    def fetch_related_queries(self, keyword: str, geo: str = "US") -> List[str]:
        """
        Fetch related queries for a keyword
        
        Args:
            keyword: Search keyword
            geo: Geographic location code
            
        Returns:
            List of related queries
        """
        try:
            from pytrends.request import TrendReq
            
            pytrends = TrendReq(hl="en-US", tz=360)
            pytrends.build_payload([keyword], geo=geo, timeframe="today 3-m")
            
            related_queries = pytrends.related_queries()
            queries = []
            
            if keyword in related_queries and related_queries[keyword]["top"] is not None:
                queries = related_queries[keyword]["top"]["query"].tolist()[:10]
            
            return queries
        except Exception as e:
            print(f"Error fetching related queries for {keyword}: {e}")
            return []
    
    def ingest(self, geo: str = "US", limit: int = 20) -> List[Memory]:
        """
        Ingest trending topics and convert to Memory objects
        
        Args:
            geo: Geographic location code
            limit: Maximum number of trends
            
        Returns:
            List of Memory objects
        """
        trends = self.fetch_trending_searches(geo, limit)
        memories = []
        
        for trend in trends:
            content = f"Trending: {trend['title']}\n"
            content += f"Traffic: {trend.get('formattedTraffic', 'N/A')}\n\n"
            content += "Related Articles:\n"
            
            for article in trend.get("articles", []):
                content += f"- {article.get('title', '')} ({article.get('source', '')})\n"
            
            memory = Memory(
                content=content,
                memory_type=MemoryType.EVENT,
                metadata=MemoryMetadata(
                    source="google_trends",
                    tags=["trending", geo.lower()],
                    additional_data={
                        "trend_title": trend["title"],
                        "traffic": trend.get("formattedTraffic", ""),
                        "geo": geo
                    }
                )
            )
            memories.append(memory)
        
        return memories
