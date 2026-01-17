"""
Hallucination Detection - Detect hallucinations in LLM responses
"""

from typing import List, Dict, Any, Optional
import re
from models.llm_router import LLMRouter, LLMProvider
from models.embeddings import EmbeddingModel
from memory.vector.store import VectorStore


class HallucinationDetector:
    """
    Detects hallucinations in LLM responses by checking against stored knowledge
    """
    
    def __init__(self):
        self.llm_router = LLMRouter()
        self.embedding_model = EmbeddingModel()
        self.vector_store = VectorStore()
    
    def detect(
        self,
        response: str,
        context: Optional[List[str]] = None,
        threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Detect hallucinations in a response
        
        Args:
            response: LLM response to check
            context: Optional context documents
            threshold: Similarity threshold for fact checking
            
        Returns:
            Dictionary with hallucination detection results
        """
        facts = self._extract_facts(response)
        hallucination_score = 0.0
        detected_issues = []
        
        for fact in facts:
            fact_check = self._check_fact(fact, context, threshold)
            if not fact_check["verified"]:
                hallucination_score += 1.0
                detected_issues.append({
                    "fact": fact,
                    "reason": fact_check["reason"],
                    "confidence": fact_check["confidence"]
                })
        
        total_facts = len(facts)
        hallucination_rate = hallucination_score / total_facts if total_facts > 0 else 0.0
        
        return {
            "has_hallucination": hallucination_rate > 0.3,
            "hallucination_rate": hallucination_rate,
            "total_facts": total_facts,
            "unverified_facts": len(detected_issues),
            "issues": detected_issues
        }
    
    def _extract_facts(self, text: str) -> List[str]:
        """
        Extract factual claims from text
        
        Args:
            text: Text to extract facts from
            
        Returns:
            List of extracted facts
        """
        facts = []
        
        sentences = re.split(r'[.!?]+', text)
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20 and any(keyword in sentence.lower() for keyword in [
                "is", "was", "are", "were", "has", "have", "according to",
                "research shows", "studies indicate", "data suggests"
            ]):
                facts.append(sentence)
        
        return facts[:10]
    
    def _check_fact(
        self,
        fact: str,
        context: Optional[List[str]],
        threshold: float
    ) -> Dict[str, Any]:
        """
        Check if a fact can be verified
        
        Args:
            fact: Factual claim to check
            context: Optional context documents
            threshold: Similarity threshold
            
        Returns:
            Verification result
        """
        fact_embedding = self.embedding_model.encode(fact)
        
        similar_memories = self.vector_store.search(
            query_embedding=fact_embedding.tolist(),
            top_k=5,
            threshold=threshold
        )
        
        if similar_memories:
            best_match = similar_memories[0]
            return {
                "verified": True,
                "confidence": best_match["similarity"],
                "reason": "Found in memory",
                "source": best_match.get("metadata", {}).get("source")
            }
        
        if context:
            context_text = " ".join(context)
            context_embedding = self.embedding_model.encode(context_text)
            similarity = self.embedding_model.similarity(
                fact_embedding[0],
                context_embedding[0]
            )
            
            if similarity >= threshold:
                return {
                    "verified": True,
                    "confidence": similarity,
                    "reason": "Found in provided context"
                }
        
        return {
            "verified": False,
            "confidence": 0.0,
            "reason": "No matching information found in memory or context"
        }
    
    async def verify_with_llm(
        self,
        response: str,
        context: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Use LLM to verify response against context
        
        Args:
            response: Response to verify
            context: Context documents
            
        Returns:
            Verification result
        """
        context_text = "\n".join(context) if context else "No context provided"
        
        prompt = f"""You are a fact-checker. Analyze the following response and determine if it contains any hallucinations or unverified claims.

Context:
{context_text}

Response to check:
{response}

Provide:
1. A score from 0-1 indicating likelihood of hallucination (0 = no hallucination, 1 = definite hallucination)
2. List any specific claims that cannot be verified from the context
3. Overall assessment

Format your response as JSON with keys: score, unverified_claims (list), assessment."""

        result = await self.llm_router.generate(
            prompt=prompt,
            provider=LLMProvider.OPENAI,
            temperature=0.3,
            max_tokens=500
        )
        
        try:
            import json
            verification = json.loads(result["content"])
            return {
                "has_hallucination": verification.get("score", 0.5) > 0.5,
                "hallucination_score": verification.get("score", 0.0),
                "unverified_claims": verification.get("unverified_claims", []),
                "assessment": verification.get("assessment", "")
            }
        except:
            return {
                "has_hallucination": False,
                "hallucination_score": 0.0,
                "unverified_claims": [],
                "assessment": "Could not parse LLM verification"
            }
