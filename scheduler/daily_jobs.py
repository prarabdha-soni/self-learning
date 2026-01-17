"""
Daily Jobs Scheduler - Automated data ingestion and processing
"""

import os
import time
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

from ingestion.news import NewsIngester
from ingestion.google_trends import GoogleTrendsIngester
from ingestion.stocks import StocksIngester
from ingestion.ecommerce import EcommerceIngester
from memory.vector.store import VectorStore
from memory.graph.store import GraphStore
from models.embeddings import EmbeddingModel

load_dotenv()

vector_store = VectorStore()
graph_store = GraphStore()
embedding_model = EmbeddingModel()

news_ingester = NewsIngester()
trends_ingester = GoogleTrendsIngester()
stocks_ingester = StocksIngester()
ecommerce_ingester = EcommerceIngester()


def ingest_news():
    """Daily news ingestion job"""
    print(f"[{datetime.now()}] Starting news ingestion...")
    try:
        memories = news_ingester.ingest(topics=["technology", "AI", "science"], limit_per_topic=5)
        
        for memory in memories:
            memory.embedding = embedding_model.encode(memory.content).tolist()
            vector_store.add_memory(memory)
        
        print(f"[{datetime.now()}] Ingested {len(memories)} news articles")
    except Exception as e:
        print(f"[{datetime.now()}] Error in news ingestion: {e}")


def ingest_trends():
    """Daily trends ingestion job"""
    print(f"[{datetime.now()}] Starting trends ingestion...")
    try:
        memories = trends_ingester.ingest(limit=10)
        
        for memory in memories:
            memory.embedding = embedding_model.encode(memory.content).tolist()
            vector_store.add_memory(memory)
        
        print(f"[{datetime.now()}] Ingested {len(memories)} trending topics")
    except Exception as e:
        print(f"[{datetime.now()}] Error in trends ingestion: {e}")


def ingest_stocks():
    """Daily stocks ingestion job"""
    print(f"[{datetime.now()}] Starting stocks ingestion...")
    try:
        memories = stocks_ingester.ingest(period="1d")
        
        for memory in memories:
            memory.embedding = embedding_model.encode(memory.content).tolist()
            vector_store.add_memory(memory)
        
        print(f"[{datetime.now()}] Ingested {len(memories)} stock data points")
    except Exception as e:
        print(f"[{datetime.now()}] Error in stocks ingestion: {e}")


def ingest_ecommerce():
    """Daily e-commerce ingestion job"""
    print(f"[{datetime.now()}] Starting e-commerce ingestion...")
    try:
        memories = ecommerce_ingester.ingest(categories=["electronics", "books"], limit_per_category=3)
        
        for memory in memories:
            memory.embedding = embedding_model.encode(memory.content).tolist()
            vector_store.add_memory(memory)
        
        print(f"[{datetime.now()}] Ingested {len(memories)} e-commerce products")
    except Exception as e:
        print(f"[{datetime.now()}] Error in e-commerce ingestion: {e}")


def cleanup_old_memories():
    """Cleanup old memories (keep last 30 days)"""
    print(f"[{datetime.now()}] Starting memory cleanup...")
    try:
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        
        with vector_store.conn.cursor() as cur:
            cur.execute("""
                DELETE FROM memories
                WHERE created_at < %s
                AND memory_type IN ('event', 'query')
            """, (cutoff_date,))
            deleted = cur.rowcount
            vector_store.conn.commit()
        
        print(f"[{datetime.now()}] Cleaned up {deleted} old memories")
    except Exception as e:
        print(f"[{datetime.now()}] Error in memory cleanup: {e}")


def main():
    """Main scheduler function"""
    scheduler = BlockingScheduler()
    
    scheduler.add_job(
        ingest_news,
        trigger=CronTrigger(hour=6, minute=0),
        id="ingest_news",
        name="Daily News Ingestion"
    )
    
    scheduler.add_job(
        ingest_trends,
        trigger=CronTrigger(hour=7, minute=0),
        id="ingest_trends",
        name="Daily Trends Ingestion"
    )
    
    scheduler.add_job(
        ingest_stocks,
        trigger=CronTrigger(hour=9, minute=0),
        id="ingest_stocks",
        name="Daily Stocks Ingestion"
    )
    
    scheduler.add_job(
        ingest_ecommerce,
        trigger=CronTrigger(hour=10, minute=0),
        id="ingest_ecommerce",
        name="Daily E-commerce Ingestion"
    )
    
    scheduler.add_job(
        cleanup_old_memories,
        trigger=CronTrigger(hour=2, minute=0),
        id="cleanup_memories",
        name="Memory Cleanup"
    )
    
    print("Scheduler started. Jobs will run at scheduled times.")
    print("Press Ctrl+C to exit.")
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped.")
        vector_store.close()
        graph_store.close()


if __name__ == "__main__":
    main()
