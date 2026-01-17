"""
Stocks Ingestion - Collect stock market data and financial information
"""

import os
from typing import List, Dict, Any
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
from memory.schemas.memory import Memory, MemoryType, MemoryMetadata


class StocksIngester:
    """
    Ingests stock market data and financial information
    """
    
    def __init__(self):
        self.default_symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "META", "NVDA"]
    
    def fetch_stock_data(
        self,
        symbol: str,
        period: str = "1mo",
        interval: str = "1d"
    ) -> Dict[str, Any]:
        """
        Fetch stock data for a symbol
        
        Args:
            symbol: Stock ticker symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
            
        Returns:
            Dictionary with stock data
        """
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period, interval=interval)
            
            if hist.empty:
                return {}
            
            info = ticker.info
            
            current_price = hist["Close"].iloc[-1]
            previous_close = hist["Close"].iloc[-2] if len(hist) > 1 else current_price
            change = current_price - previous_close
            change_percent = (change / previous_close * 100) if previous_close > 0 else 0
            
            return {
                "symbol": symbol,
                "name": info.get("longName", symbol),
                "current_price": float(current_price),
                "previous_close": float(previous_close),
                "change": float(change),
                "change_percent": float(change_percent),
                "volume": int(hist["Volume"].iloc[-1]),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", None),
                "52_week_high": float(hist["High"].max()),
                "52_week_low": float(hist["Low"].min()),
                "sector": info.get("sector", ""),
                "industry": info.get("industry", "")
            }
        except Exception as e:
            print(f"Error fetching stock data for {symbol}: {e}")
            return {}
    
    def fetch_news(self, symbol: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Fetch news for a stock symbol
        
        Args:
            symbol: Stock ticker symbol
            limit: Maximum number of news articles
            
        Returns:
            List of news articles
        """
        try:
            ticker = yf.Ticker(symbol)
            news = ticker.news[:limit]
            
            articles = []
            for article in news:
                articles.append({
                    "title": article.get("title", ""),
                    "link": article.get("link", ""),
                    "publisher": article.get("publisher", ""),
                    "published": datetime.fromtimestamp(article.get("providerPublishTime", 0))
                })
            
            return articles
        except Exception as e:
            print(f"Error fetching news for {symbol}: {e}")
            return []
    
    def ingest(self, symbols: List[str] = None, period: str = "1mo") -> List[Memory]:
        """
        Ingest stock data and convert to Memory objects
        
        Args:
            symbols: List of stock symbols
            period: Time period for data
            
        Returns:
            List of Memory objects
        """
        symbols = symbols or self.default_symbols
        memories = []
        
        for symbol in symbols:
            stock_data = self.fetch_stock_data(symbol, period)
            if not stock_data:
                continue
            
            content = f"Stock: {stock_data['name']} ({symbol})\n"
            content += f"Current Price: ${stock_data['current_price']:.2f}\n"
            content += f"Change: ${stock_data['change']:.2f} ({stock_data['change_percent']:.2f}%)\n"
            content += f"Volume: {stock_data['volume']:,}\n"
            
            if stock_data.get("market_cap"):
                content += f"Market Cap: ${stock_data['market_cap']:,}\n"
            
            if stock_data.get("pe_ratio"):
                content += f"P/E Ratio: {stock_data['pe_ratio']:.2f}\n"
            
            content += f"52 Week Range: ${stock_data['52_week_low']:.2f} - ${stock_data['52_week_high']:.2f}\n"
            content += f"Sector: {stock_data.get('sector', 'N/A')}\n"
            content += f"Industry: {stock_data.get('industry', 'N/A')}\n"
            
            news = self.fetch_news(symbol, limit=3)
            if news:
                content += "\nRecent News:\n"
                for article in news:
                    content += f"- {article['title']} ({article['publisher']})\n"
            
            memory = Memory(
                content=content,
                memory_type=MemoryType.FACT,
                metadata=MemoryMetadata(
                    source="stocks",
                    tags=["stocks", symbol.lower(), stock_data.get("sector", "").lower()],
                    additional_data={
                        "symbol": symbol,
                        "price": stock_data["current_price"],
                        "change_percent": stock_data["change_percent"],
                        "market_cap": stock_data.get("market_cap", 0)
                    }
                )
            )
            memories.append(memory)
        
        return memories
