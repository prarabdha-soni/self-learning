"""
Memory schemas for vector and graph storage
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from enum import Enum
from pydantic import BaseModel, Field


class MemoryType(str, Enum):
    FACT = "fact"
    EVENT = "event"
    RELATIONSHIP = "relationship"
    QUERY = "query"
    RESPONSE = "response"
    CONTEXT = "context"


class MemoryMetadata(BaseModel):
    """Metadata for memory entries"""
    source: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    tags: List[str] = Field(default_factory=list)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    additional_data: Dict[str, Any] = Field(default_factory=dict)


class Memory(BaseModel):
    """Memory entry schema"""
    id: Optional[str] = None
    content: str
    memory_type: MemoryType
    metadata: MemoryMetadata = Field(default_factory=MemoryMetadata)
    embedding: Optional[List[float]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True
