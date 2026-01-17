"""
End-to-End AI System Flow
Integrates: ingestion → embedding → memory → RAG → tools → rerank → eval
"""

import asyncio
from typing import List, Dict, Any
import json

# Core components
from models.embeddings import EmbeddingModel
from models.reranker import RerankerModel
from models.llm_router import LLMRouter

# Ingestion
from ingestion.news import NewsIngester

# Memory systems
from memory.vector.store import VectorStore
from memory.graph.store import GraphStore
from memory.schemas.memory import Memory

# RAG & Tools
from apps.rag.retriever import RAGRetriever, SimpleChunker
from apps.tools.registry import default_registry
from apps.monitoring.logger import Logger

# Evaluation
from eval.accuracy import AccuracyEvaluator
from eval.hallucination import HallucinationDetector

# Knowledge graph
from apps.knowledge.graph import SimpleKnowledgeGraph


class EndToEndPipeline:
    """Complete AI system pipeline"""
    
    def __init__(self):
        # Core models
        self.embedding_model = EmbeddingModel()
        self.reranker = RerankerModel()
        self.llm_router = LLMRouter()
        
        # Memory systems
        self.vector_store = VectorStore()
        self.graph_store = GraphStore()
        
        # RAG & Tools
        self.rag_retriever = RAGRetriever()
        self.chunker = SimpleChunker()
        self.tool_registry = default_registry
        
        # Knowledge graph
        self.knowledge_graph = SimpleKnowledgeGraph()
        
        # Evaluation
        self.accuracy_eval = AccuracyEvaluator()
        self.hallucination_detector = HallucinationDetector()
        
        # Logging
        self.logger = Logger("end_to_end_pipeline")
        
        # Ingestion
        self.news_ingester = NewsIngester()
    
    async def ingest_data(self, sources: List[str]) -> List[Dict[str, Any]]:
        """
        Step 1: Ingest data from multiple sources
        """
        self.logger.info("Starting data ingestion", {"sources": sources})
        
        documents = []
        
        # Ingest from different sources
        try:
            # Example: Ingest sample data
            sample_data = [
                {
                    "title": "AI Advances",
                    "content": "Recent breakthroughs in large language models have revolutionized NLP.",
                    "source": "tech_news",
                    "timestamp": "2024-01-17"
                },
                {
                    "title": "RAG Systems",
                    "content": "Retrieval Augmented Generation improves LLM accuracy by providing external knowledge.",
                    "source": "ai_blog",
                    "timestamp": "2024-01-17"
                },
                {
                    "title": "Knowledge Graphs",
                    "content": "Knowledge graphs enable semantic reasoning and entity relationship discovery.",
                    "source": "research",
                    "timestamp": "2024-01-17"
                }
            ]
            
            documents.extend(sample_data)
            self.logger.info("Data ingestion complete", {"total_documents": len(documents)})
            
        except Exception as e:
            self.logger.error("Ingestion failed", error=e)
        
        return documents
    
    async def chunk_and_embed(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Step 2: Chunk documents and create embeddings
        """
        self.logger.info("Chunking and embedding documents", {"count": len(documents)})
        
        chunked_docs = []
        
        for doc in documents:
            # Combine content
            full_text = f"{doc.get('title', '')}. {doc.get('content', '')}"
            
            # Chunk by sentences
            chunks = self.chunker.chunk_by_sentences(full_text, chunk_size=2)
            
            for i, chunk in enumerate(chunks):
                # Create embedding
                embedding = self.embedding_model.encode(chunk)
                # Ensure it's 1D
                if embedding.ndim > 1:
                    embedding = embedding[0]
                
                chunked_docs.append({
                    "id": f"{doc['source']}_{i}",
                    "text": chunk,
                    "embedding": embedding,
                    "source": doc["source"],
                    "original_title": doc.get("title"),
                    "timestamp": doc.get("timestamp")
                })
        
        self.logger.info("Chunking and embedding complete", {
            "total_chunks": len(chunked_docs),
            "embedding_dim": len(chunked_docs[0]["embedding"]) if chunked_docs else 0
        })
        
        return chunked_docs
    
    async def store_in_memory(self, chunked_docs: List[Dict[str, Any]]) -> None:
        """
        Step 3: Store in vector and graph memory
        """
        self.logger.info("Storing documents in memory", {"count": len(chunked_docs)})
        
        # Store in vector store
        for doc in chunked_docs:
            await self.vector_store.add(
                doc["embedding"],
                doc["text"],
                {
                    "id": doc["id"],
                    "source": doc["source"],
                    "title": doc["original_title"]
                }
            )
        
        # Build knowledge graph
        for doc in chunked_docs:
            # Add entity for source
            source_entity = self.knowledge_graph.add_entity(
                doc["source"],
                doc["source"].replace("_", " ").title(),
                "DataSource"
            )
            
            # Add entity for document
            doc_entity = self.knowledge_graph.add_entity(
                doc["id"],
                doc["original_title"],
                "Document"
            )
            
            # Relate them
            self.knowledge_graph.add_relationship(
                doc["id"],
                doc["source"],
                "from_source"
            )
        
        self.logger.info("Storage complete", {
            "vector_store_items": len(chunked_docs),
            "knowledge_graph_entities": len(self.knowledge_graph.entities)
        })
    
    async def rag_retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Step 4: RAG retrieval
        """
        self.logger.info("RAG retrieval", {"query": query, "top_k": top_k})
        
        # Retrieve from vector store
        query_embedding = self.embedding_model.encode(query)
        if query_embedding.ndim > 1:
            query_embedding = query_embedding[0]
            
        results = await self.vector_store.search(query_embedding, top_k=top_k*2)
        
        # Convert tuples to dicts
        rag_results = []
        for i, (text, score, metadata) in enumerate(results):
            rag_results.append({
                "id": i,
                "text": text,
                "score": score,
                "metadata": metadata or {}
            })
        
        self.logger.info("RAG retrieval complete", {"results": len(rag_results)})
        
        return rag_results or []
    
    async def rerank_results(
        self, 
        query: str, 
        results: List[Dict[str, Any]], 
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Step 5: Rerank results
        """
        if not results:
            return []
        
        self.logger.info("Reranking results", {"input_count": len(results)})
        
        # Extract texts
        texts = [r.get("text", str(r)) for r in results]
        
        # Rerank
        ranked = self.reranker.rerank(query, texts, top_k=top_k)
        
        # Map back to results
        reranked_results = []
        for idx, score, text in ranked:
            if idx < len(results):
                result = results[idx].copy()
                result["rerank_score"] = score
                reranked_results.append(result)
        
        self.logger.info("Reranking complete", {"output_count": len(reranked_results)})
        
        return reranked_results
    
    async def use_tools(self, query: str) -> str:
        """
        Step 6: Use tools if needed
        """
        self.logger.info("Tool usage", {"query": query})
        
        # Check if query needs math
        if "calculate" in query.lower() or "+" in query or "*" in query:
            try:
                # Extract expression (simplified)
                expr = query.split("calculate")[-1].strip() if "calculate" in query.lower() else query
                result = await self.tool_registry.execute_tool("calculator", expression=expr)
                self.logger.info("Calculator tool used", {"result": result})
                return result
            except Exception as e:
                self.logger.warning("Calculator failed", {"error": str(e)})
        
        return None
    
    async def generate_response(
        self, 
        query: str, 
        context: List[str]
    ) -> str:
        """
        Step 7: Generate response using LLM
        """
        self.logger.info("Generating response", {"query": query})
        
        # Build prompt with context
        context_text = "\n".join(context)
        prompt = f"""Based on the following context, answer the question:

Context:
{context_text}

Question: {query}

Answer:"""
        
        # Generate using LLM
        response = await self.llm_router.generate(
            prompt,
            system_prompt="You are a helpful AI assistant. Answer based on the provided context.",
            temperature=0.7,
            max_tokens=500
        )
        
        answer = response.get("content", "")
        self.logger.info("Response generated", {"length": len(answer)})
        
        return answer
    
    async def evaluate_response(
        self, 
        query: str,
        response: str, 
        context: List[str]
    ) -> Dict[str, Any]:
        """
        Step 8: Evaluate response quality
        """
        self.logger.info("Evaluating response", {"response_length": len(response)})
        
        evaluation = {
            "query": query,
            "response": response,
            "scores": {}
        }
        
        # Check hallucination
        try:
            hallucination_result = self.hallucination_detector.detect(response, context)
            # Handle both dict and float returns
            if isinstance(hallucination_result, dict):
                hallucination_score = hallucination_result.get("hallucination_rate", hallucination_result.get("score", 0.5))
            else:
                hallucination_score = float(hallucination_result)
            evaluation["scores"]["hallucination"] = hallucination_score
            self.logger.info("Hallucination check", {"score": hallucination_result})
        except Exception as e:
            self.logger.warning("Hallucination check failed", {"error": str(e)})
            evaluation["scores"]["hallucination"] = 0.5
        
        # Overall quality
        hallucination_val = evaluation["scores"].get("hallucination", 0.5)
        if isinstance(hallucination_val, dict):
            hallucination_val = hallucination_val.get("hallucination_rate", 0.5)
        evaluation["quality"] = "good" if float(hallucination_val) < 0.5 else "needs_review"
        
        self.logger.info("Evaluation complete", {"quality": evaluation["quality"]})
        
        return evaluation
    
    async def run_complete_flow(self, query: str) -> Dict[str, Any]:
        """
        Execute complete end-to-end flow
        """
        print("\n" + "="*70)
        print("🚀 END-TO-END AI SYSTEM FLOW")
        print("="*70)
        
        result = {
            "query": query,
            "steps": {}
        }
        
        try:
            # Step 1: Ingest
            print("\n📥 Step 1: INGESTION")
            documents = await self.ingest_data(["tech_news", "ai_blog", "research"])
            result["steps"]["ingestion"] = {
                "status": "success",
                "documents": len(documents)
            }
            print(f"   ✓ Ingested {len(documents)} documents")
            
            # Step 2: Embed & Chunk
            print("\n🔀 Step 2: CHUNKING & EMBEDDING")
            chunked_docs = await self.chunk_and_embed(documents)
            result["steps"]["embedding"] = {
                "status": "success",
                "chunks": len(chunked_docs)
            }
            print(f"   ✓ Created {len(chunked_docs)} chunks")
            
            # Step 3: Store in Memory
            print("\n💾 Step 3: MEMORY STORAGE")
            await self.store_in_memory(chunked_docs)
            result["steps"]["memory"] = {
                "status": "success",
                "vector_items": len(chunked_docs),
                "graph_entities": len(self.knowledge_graph.entities)
            }
            print(f"   ✓ Stored in vector memory and knowledge graph")
            
            # Step 4: RAG Retrieve
            print("\n🔍 Step 4: RAG RETRIEVAL")
            raw_results = await self.rag_retrieve(query, top_k=5)
            result["steps"]["rag"] = {
                "status": "success",
                "results": len(raw_results)
            }
            print(f"   ✓ Retrieved {len(raw_results)} documents")
            
            # Step 5: Rerank
            print("\n📊 Step 5: RERANKING")
            reranked = await self.rerank_results(query, raw_results, top_k=3)
            result["steps"]["reranking"] = {
                "status": "success",
                "results": len(reranked)
            }
            print(f"   ✓ Reranked to top {len(reranked)} results")
            
            # Display reranked results
            for i, res in enumerate(reranked, 1):
                score = res.get("rerank_score", 0)
                text = res.get("text", str(res))[:60]
                print(f"      {i}. [{score:.2f}] {text}...")
            
            # Step 6: Tools
            print("\n🔧 Step 6: TOOL USAGE (if needed)")
            tool_result = await self.use_tools(query)
            result["steps"]["tools"] = {
                "status": "success",
                "used": tool_result is not None
            }
            if tool_result:
                print(f"   ✓ Tool result: {tool_result}")
            else:
                print(f"   ✓ No tools needed for this query")
            
            # Step 7: Generate Response
            print("\n🤖 Step 7: RESPONSE GENERATION")
            context_texts = [r.get("text", "") for r in reranked]
            response = await self.generate_response(query, context_texts)
            result["steps"]["generation"] = {
                "status": "success",
                "response_length": len(response)
            }
            print(f"   ✓ Generated response ({len(response)} chars)")
            print(f"\n   Response:\n   {response[:200]}...")
            
            # Step 8: Evaluate
            print("\n✅ Step 8: EVALUATION")
            evaluation = await self.evaluate_response(query, response, context_texts)
            result["steps"]["evaluation"] = {
                "status": "success",
                "quality": evaluation["quality"],
                "scores": evaluation["scores"]
            }
            print(f"   ✓ Quality: {evaluation['quality']}")
            print(f"   ✓ Hallucination score: {evaluation['scores'].get('hallucination', 'N/A')}")
            
            result["status"] = "success"
            result["final_response"] = response
            
        except Exception as e:
            self.logger.error("Pipeline failed", error=e)
            result["status"] = "failed"
            result["error"] = str(e)
        
        print("\n" + "="*70)
        print("✨ FLOW COMPLETE")
        print("="*70 + "\n")
        
        return result


async def main():
    """Run complete end-to-end flow"""
    
    pipeline = EndToEndPipeline()
    
    # Example queries
    queries = [
        "What is RAG and how does it improve LLM accuracy?",
        "Tell me about knowledge graphs and semantic reasoning",
    ]
    
    results = []
    for query in queries:
        result = await pipeline.run_complete_flow(query)
        results.append(result)
    
    # Print summary
    print("\n" + "="*70)
    print("📊 SUMMARY")
    print("="*70)
    print(f"Processed {len(results)} queries")
    for i, result in enumerate(results, 1):
        status = result.get("status", "unknown")
        print(f"{i}. Query: {result['query'][:50]}... → {status.upper()}")
    
    # Save results
    with open("pipeline_results.json", "w") as f:
        json.dump(results, f, indent=2, default=str)
    print("\n✓ Results saved to pipeline_results.json")


if __name__ == "__main__":
    asyncio.run(main())
