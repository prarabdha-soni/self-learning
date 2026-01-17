"""
Initialize graph database schema
"""

import os
from dotenv import load_dotenv
from memory.graph.store import GraphStore

if __name__ == "__main__":
    load_dotenv()
    store = GraphStore()
    store.initialize()
    print("Graph database initialized successfully")
