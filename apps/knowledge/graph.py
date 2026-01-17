"""
Simple Knowledge Graph - Base implementation
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class Entity:
    """Knowledge graph entity"""
    id: str
    name: str
    type: str
    properties: Dict = field(default_factory=dict)
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        return isinstance(other, Entity) and self.id == other.id


@dataclass
class Relationship:
    """Relationship between entities"""
    source: Entity
    target: Entity
    relation_type: str
    properties: Dict = field(default_factory=dict)


class SimpleKnowledgeGraph:
    """Simple in-memory knowledge graph"""
    
    def __init__(self):
        self.entities: Dict[str, Entity] = {}
        self.relationships: List[Relationship] = []
        self.relation_index: Dict[str, List[Relationship]] = {}
    
    def add_entity(self, id: str, name: str, entity_type: str, **properties) -> Entity:
        """Add entity to graph"""
        entity = Entity(id, name, entity_type, properties)
        self.entities[id] = entity
        return entity
    
    def add_relationship(
        self, 
        source_id: str, 
        target_id: str, 
        relation_type: str,
        **properties
    ) -> Relationship:
        """Add relationship between entities"""
        source = self.entities.get(source_id)
        target = self.entities.get(target_id)
        
        if not source or not target:
            raise ValueError("Source or target entity not found")
        
        relationship = Relationship(source, target, relation_type, properties)
        self.relationships.append(relationship)
        
        # Index by relation type
        if relation_type not in self.relation_index:
            self.relation_index[relation_type] = []
        self.relation_index[relation_type].append(relationship)
        
        return relationship
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """Get entity by ID"""
        return self.entities.get(entity_id)
    
    def get_entity_relationships(self, entity_id: str) -> List[Relationship]:
        """Get all relationships for an entity"""
        entity = self.get_entity(entity_id)
        if not entity:
            return []
        
        relationships = []
        for rel in self.relationships:
            if rel.source.id == entity_id or rel.target.id == entity_id:
                relationships.append(rel)
        
        return relationships
    
    def find_by_type(self, entity_type: str) -> List[Entity]:
        """Find entities by type"""
        return [e for e in self.entities.values() if e.type == entity_type]
    
    def find_path(
        self, 
        source_id: str, 
        target_id: str,
        max_depth: int = 3
    ) -> Optional[List[Entity]]:
        """Find path between two entities (BFS)"""
        source = self.get_entity(source_id)
        target = self.get_entity(target_id)
        
        if not source or not target:
            return None
        
        visited = {source_id}
        queue = [(source, [source])]
        depth = 0
        
        while queue and depth < max_depth:
            entity, path = queue.pop(0)
            
            if entity.id == target_id:
                return path
            
            # Find connected entities
            for rel in self.relationships:
                next_entity = None
                if rel.source.id == entity.id:
                    next_entity = rel.target
                elif rel.target.id == entity.id:
                    next_entity = rel.source
                
                if next_entity and next_entity.id not in visited:
                    visited.add(next_entity.id)
                    queue.append((next_entity, path + [next_entity]))
            
            depth += 1
        
        return None
    
    def get_related_entities(
        self, 
        entity_id: str, 
        relation_type: str = None
    ) -> List[Entity]:
        """Get entities related to a given entity"""
        entity = self.get_entity(entity_id)
        if not entity:
            return []
        
        related = []
        for rel in self.relationships:
            if rel.source.id == entity_id:
                if not relation_type or rel.relation_type == relation_type:
                    related.append(rel.target)
            elif rel.target.id == entity_id:
                if not relation_type or rel.relation_type == relation_type:
                    related.append(rel.source)
        
        return related
    
    def to_dict(self) -> Dict:
        """Export graph to dictionary"""
        return {
            "entities": [
                {
                    "id": e.id,
                    "name": e.name,
                    "type": e.type,
                    "properties": e.properties
                }
                for e in self.entities.values()
            ],
            "relationships": [
                {
                    "source": r.source.id,
                    "target": r.target.id,
                    "type": r.relation_type,
                    "properties": r.properties
                }
                for r in self.relationships
            ]
        }
    
    def __len__(self) -> int:
        """Number of entities"""
        return len(self.entities)
    
    def __repr__(self) -> str:
        return f"KnowledgeGraph(entities={len(self.entities)}, relationships={len(self.relationships)})"
