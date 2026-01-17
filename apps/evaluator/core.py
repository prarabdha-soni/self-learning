"""
EvalCore - Central evaluation system
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from eval.hallucination import HallucinationDetector
from eval.accuracy import AccuracyEvaluator
from eval.cost import CostTracker
from models.llm_router import LLMRouter


class EvalCore:
    """
    Central evaluation system that coordinates all evaluation modules
    """
    
    def __init__(self):
        self.hallucination_detector = HallucinationDetector()
        self.accuracy_evaluator = AccuracyEvaluator()
        self.cost_tracker = CostTracker()
        self.llm_router = LLMRouter()
    
    async def evaluate_response(
        self,
        response: str,
        reference: Optional[str] = None,
        context: Optional[List[str]] = None,
        track_cost: bool = True,
        usage_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive evaluation of an LLM response
        
        Args:
            response: LLM response to evaluate
            reference: Optional reference/ground truth
            context: Optional context documents
            track_cost: Whether to track cost
            usage_info: Optional usage information for cost tracking
            
        Returns:
            Comprehensive evaluation results
        """
        results = {
            "response": response,
            "timestamp": datetime.utcnow().isoformat(),
            "evaluations": {}
        }
        
        hallucination_result = self.hallucination_detector.detect(response, context)
        results["evaluations"]["hallucination"] = hallucination_result
        
        if reference:
            accuracy_result = self.accuracy_evaluator.evaluate_single(response, reference)
            results["evaluations"]["accuracy"] = accuracy_result
        
        if track_cost and usage_info:
            self.cost_tracker.track_usage(
                provider=usage_info.get("provider", "unknown"),
                model=usage_info.get("model", "unknown"),
                input_tokens=usage_info.get("input_tokens", 0),
                output_tokens=usage_info.get("output_tokens", 0),
                metadata=usage_info.get("metadata")
            )
        
        results["overall_score"] = self._calculate_overall_score(results["evaluations"])
        
        return results
    
    def _calculate_overall_score(self, evaluations: Dict[str, Any]) -> float:
        """Calculate overall evaluation score"""
        scores = []
        
        if "hallucination" in evaluations:
            hallucination_rate = evaluations["hallucination"].get("hallucination_rate", 0.0)
            scores.append(1.0 - hallucination_rate)
        
        if "accuracy" in evaluations:
            accuracy_data = evaluations["accuracy"]
            if "rouge" in accuracy_data:
                rouge_f1 = accuracy_data["rouge"]["rougeL"]["f1"]
                scores.append(rouge_f1)
            if "semantic_similarity" in accuracy_data:
                sim = accuracy_data["semantic_similarity"]["mean_similarity"]
                scores.append(sim)
        
        return sum(scores) / len(scores) if scores else 0.0
    
    async def batch_evaluate(
        self,
        responses: List[str],
        references: Optional[List[str]] = None,
        contexts: Optional[List[List[str]]] = None
    ) -> Dict[str, Any]:
        """
        Batch evaluation of multiple responses
        
        Args:
            responses: List of responses to evaluate
            references: Optional list of references
            contexts: Optional list of context lists
            
        Returns:
            Batch evaluation results
        """
        results = []
        
        for i, response in enumerate(responses):
            reference = references[i] if references and i < len(references) else None
            context = contexts[i] if contexts and i < len(contexts) else None
            
            eval_result = await self.evaluate_response(response, reference, context)
            results.append(eval_result)
        
        summary = self._summarize_batch_results(results)
        
        return {
            "individual_results": results,
            "summary": summary
        }
    
    def _summarize_batch_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize batch evaluation results"""
        overall_scores = [r.get("overall_score", 0.0) for r in results]
        hallucination_rates = [
            r["evaluations"]["hallucination"]["hallucination_rate"]
            for r in results
            if "hallucination" in r["evaluations"]
        ]
        
        return {
            "total_responses": len(results),
            "mean_overall_score": sum(overall_scores) / len(overall_scores) if overall_scores else 0.0,
            "mean_hallucination_rate": sum(hallucination_rates) / len(hallucination_rates) if hallucination_rates else 0.0,
            "high_quality_count": sum(1 for score in overall_scores if score > 0.8),
            "low_quality_count": sum(1 for score in overall_scores if score < 0.5)
        }
    
    def get_cost_stats(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get cost statistics"""
        return self.cost_tracker.get_usage_stats(start_date, end_date)
    
    def get_daily_costs(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get daily cost breakdown"""
        return self.cost_tracker.get_daily_costs(days)
