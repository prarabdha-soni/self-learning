"""
Graph Store - Falls back to in-memory when Neo4j unavailable
"""

import os
import uuid
from typing import List, Dict, Any, Optional
from memory.schemas.memory import Memory, MemoryType


class GraphStore:
    """
    Graph store with Neo4j fallback to in-memory storage
    """
    
    def __init__(
        self,
        uri: str = None,
        user: str = None,
        password: str = None
    ):
        self.uri = uri or os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.user = user or os.getenv("NEO4J_USER", "neo4j")
        self.password = password or os.getenv("NEO4J_PASSWORD", "ai_password")
        self.driver = None
        self.in_memory = True
        self.nodes: Dict[str, Dict] = {}
        self.relationships: List[tuple] = []
        self._connect()
    
    def _connect(self):
        """Establish connection (with fallback to in-memory)"""
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            self.driver.verify_connectivity()
            print("Connected to Neo4j graph database")
            self.in_memory = False
        except Exception as e:
            print(f"Neo4j unavailable ({str(e)[:50]}...), using in-memory storage")
            self.in_memory = True
    
    def initialize(self):
        """Initialize graph database schema (no-op for in-memory)"""
        if not self.in_memory:
            with self.driver.session() as session:
                session.run("""
                    CREATE CONSTRAINT IF NOT EXISTS FOR (m:Memory) REQUIRE m.id IS UNIQUE
                """)
                if not self.in_memory:
                    session.run("""
                        CREATE INDEX IF NOT EXISTS FOR (m:Memory) ON (m.memory_type)
                    """)
                    session.run("""
                        CREATE INDEX IF NOT EXISTS FOR (m:Memory) ON (m.created_at)
                    """)
            print("Graph store initialized")
    
    def add_memory(self, memory: Memory, relationships: List[Dict[str, Any]] = None) -> str:
        """Add a memory node to the graph"""
        import json
        from datetime import datetime
        
        memory_id = memory.id or str(uuid.uuid4())
        relationships = relationships or []
        
        # Store in-memory
        self.nodes[memory_id] = {
            "id": memory_id,
            "content": memory.content,
            "memory_type": memory.memory_type,
            "metadata": memory.metadata.dict() if hasattr(memory.metadata, 'dict') else memory.metadata,
            "created_at": memory.created_at.isoformat() if hasattr(memory.created_at, 'isoformat') else str(memory.created_at),
            "updated_at": memory.updated_at.isoformat() if hasattr(memory.updated_at, 'isoformat') else str(memory.updated_at)
        }
        
        # Store relationships
        for rel in relationships:
            self.relationships.append((rel["from_id"], rel["to_id"], rel.get("type", "RELATES_TO"), rel.get("weight", 1.0)))
        
        if not self.in_memory:
            with self.driver.session() as session:
                session.run("""
                    CREATE (m:Memory {
                        id: $id,
                        content: $content,
                        memory_type: $memory_type,
                        created_at: $created_at
                    })
                """, {
                    "id": memory_id,
                    "content": memory.content,
                    "memory_type": memory.memory_type,
                    "created_at": str(memory.created_at)
                })
        
        return memory_id
    
    def create_relationship(
        self,
        from_id: str,
        to_id: str,
        relationship_type: str,
        weight: float = 1.0
    ):
        """Create a relationship between two memory nodes"""
        self.relationships.append((from_id, to_id, relationship_type, weight))
        
        if not self.in_memory:
            with self.driver.session() as session:
                session.run("""
                    MATCH (a:Memory {id: $from_id})
                    MATCH (b:Memory {id: $to_id})
                    MERGE (a)-[r:RELATES_TO {type: $type, weight: $weight}]->(b)
                """, {
                    "from_id": from_id,
                    "to_id": to_id,
                    "type": relationship_type,
                    "weight": weight
                })
    
    def query(
        self,
        cypher_query: str,
        parameters: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """Execute a query"""
        parameters = parameters or {}
        
        if not self.in_memory:
            with self.driver.session() as session:
                result = session.run(cypher_query, parameters)
                return [dict(record) for record in result]
        
        return []
    
    def find_related_memories(
        self,
        memory_id: str,
        relationship_type: str = None,
        max_depth: int = 2,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Find memories related to a given memory"""
        if memory_id not in self.nodes:
            return []
        
        results = []
        visited = set()
        queue = [(memory_id, 0)]
        
        while queue and len(results) < limit:
            current_id, depth = queue.pop(0)
            
            if current_id in visited or depth >= max_depth:
                continue
            
            visited.add(current_id)
            
            # Find related nodes
            for from_id, to_id, rel_type, _ in self.relationships:
                if from_id == current_id:
                    if relationship_type is None or rel_type == relationship_type:
                        if to_id in self.nodes and to_id not in visited:
                            results.append({
                                "id": to_id,
                                "content": self.nodes[to_id]["content"],
                                "memory_type": self.nodes[to_id]["memory_type"],
                                "depth": depth + 1
                            })
                            queue.append((to_id, depth + 1))
        
        return results[:limit]
    
    def get_memory(self, memory_id: str) -> Optional[Dict[str, Any]]:
        """Get a memory node by ID"""
        if memory_id in self.nodes:
            return self.nodes[memory_id]
        return None
    
    def delete_memory(self, memory_id: str) -> bool:
        """Delete a memory node and its relationships"""
        if memory_id in self.nodes:
            del self.nodes[memory_id]
            self.relationships = [(f, t, r, w) for f, t, r, w in self.relationships if f != memory_id and t != memory_id]
            return True
        return False
    
    def close(self):
        """Close Neo4j driver connection"""
        if self.driver:
            self.driver.close()
