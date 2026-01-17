"""
Initialize vector database schema
"""

import os
from dotenv import load_dotenv
from memory.vector.store import VectorStore

if __name__ == "__main__":
    load_dotenv()
    store = VectorStore()
    store.initialize()
    print("Vector database initialized successfully")
