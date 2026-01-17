"""
Accuracy Evaluation - Evaluate accuracy of LLM responses
"""

from typing import List, Dict, Any, Optional
from rouge_score import rouge_scorer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import numpy as np


class AccuracyEvaluator:
    """
    Evaluates accuracy of LLM responses using various metrics
    """
    
    def __init__(self):
        self.rouge_scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
    
    def evaluate(
        self,
        predictions: List[str],
        references: List[str],
        metrics: List[str] = None
    ) -> Dict[str, Any]:
        """
        Evaluate predictions against references
        
        Args:
            predictions: List of predicted responses
            references: List of reference/ground truth responses
            metrics: List of metrics to compute (rouge, exact_match, semantic_similarity)
            
        Returns:
            Dictionary with evaluation metrics
        """
        metrics = metrics or ["rouge", "exact_match"]
        results = {}
        
        if len(predictions) != len(references):
            raise ValueError("Predictions and references must have the same length")
        
        if "rouge" in metrics:
            results["rouge"] = self._compute_rouge(predictions, references)
        
        if "exact_match" in metrics:
            results["exact_match"] = self._compute_exact_match(predictions, references)
        
        if "semantic_similarity" in metrics:
            results["semantic_similarity"] = self._compute_semantic_similarity(predictions, references)
        
        return results
    
    def _compute_rouge(self, predictions: List[str], references: List[str]) -> Dict[str, float]:
        """Compute ROUGE scores"""
        rouge1_scores = []
        rouge2_scores = []
        rougeL_scores = []
        
        for pred, ref in zip(predictions, references):
            scores = self.rouge_scorer.score(ref, pred)
            rouge1_scores.append(scores['rouge1'].fmeasure)
            rouge2_scores.append(scores['rouge2'].fmeasure)
            rougeL_scores.append(scores['rougeL'].fmeasure)
        
        return {
            "rouge1": {
                "precision": np.mean([s.precision for s in [self.rouge_scorer.score(r, p)['rouge1'] for p, r in zip(predictions, references)]]),
                "recall": np.mean([s.recall for s in [self.rouge_scorer.score(r, p)['rouge1'] for p, r in zip(predictions, references)]]),
                "f1": np.mean(rouge1_scores)
            },
            "rouge2": {
                "precision": np.mean([s.precision for s in [self.rouge_scorer.score(r, p)['rouge2'] for p, r in zip(predictions, references)]]),
                "recall": np.mean([s.recall for s in [self.rouge_scorer.score(r, p)['rouge2'] for p, r in zip(predictions, references)]]),
                "f1": np.mean(rouge2_scores)
            },
            "rougeL": {
                "precision": np.mean([s.precision for s in [self.rouge_scorer.score(r, p)['rougeL'] for p, r in zip(predictions, references)]]),
                "recall": np.mean([s.recall for s in [self.rouge_scorer.score(r, p)['rougeL'] for p, r in zip(predictions, references)]]),
                "f1": np.mean(rougeL_scores)
            }
        }
    
    def _compute_exact_match(self, predictions: List[str], references: List[str]) -> float:
        """Compute exact match accuracy"""
        matches = sum(1 for p, r in zip(predictions, references) if p.strip().lower() == r.strip().lower())
        return matches / len(predictions) if predictions else 0.0
    
    def _compute_semantic_similarity(
        self,
        predictions: List[str],
        references: List[str]
    ) -> Dict[str, float]:
        """Compute semantic similarity using embeddings"""
        from models.embeddings import EmbeddingModel
        
        embedding_model = EmbeddingModel()
        
        pred_embeddings = embedding_model.encode(predictions)
        ref_embeddings = embedding_model.encode(references)
        
        similarities = []
        for pred_emb, ref_emb in zip(pred_embeddings, ref_embeddings):
            similarity = embedding_model.similarity(pred_emb, ref_emb)
            similarities.append(similarity)
        
        return {
            "mean_similarity": np.mean(similarities),
            "std_similarity": np.std(similarities),
            "min_similarity": np.min(similarities),
            "max_similarity": np.max(similarities)
        }
    
    def evaluate_single(
        self,
        prediction: str,
        reference: str
    ) -> Dict[str, Any]:
        """
        Evaluate a single prediction against a reference
        
        Args:
            prediction: Predicted response
            reference: Reference response
            
        Returns:
            Evaluation metrics
        """
        return self.evaluate([prediction], [reference])
    
    def compare_responses(
        self,
        response1: str,
        response2: str
    ) -> Dict[str, Any]:
        """
        Compare two responses for similarity
        
        Args:
            response1: First response
            response2: Second response
            
        Returns:
            Comparison metrics
        """
        from models.embeddings import EmbeddingModel
        
        embedding_model = EmbeddingModel()
        
        emb1 = embedding_model.encode(response1)
        emb2 = embedding_model.encode(response2)
        
        semantic_sim = embedding_model.similarity(emb1[0], emb2[0])
        
        rouge_scores = self.rouge_scorer.score(response1, response2)
        
        return {
            "semantic_similarity": float(semantic_sim),
            "rouge1": rouge_scores['rouge1'].fmeasure,
            "rouge2": rouge_scores['rouge2'].fmeasure,
            "rougeL": rouge_scores['rougeL'].fmeasure
        }
