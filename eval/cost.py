"""
Cost Tracker - Track and analyze LLM API costs
"""

import os
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import json


class CostTracker:
    """
    Tracks costs for LLM API usage
    """
    
    def __init__(self, storage_path: str = "cost_data.json"):
        self.storage_path = storage_path
        self.cost_data = self._load_data()
        
        self.pricing = {
            "openai": {
                "gpt-4": {"input": 0.03, "output": 0.06},
                "gpt-4-turbo": {"input": 0.01, "output": 0.03},
                "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002}
            },
            "anthropic": {
                "claude-3-opus": {"input": 0.015, "output": 0.075},
                "claude-3-sonnet": {"input": 0.003, "output": 0.015},
                "claude-3-haiku": {"input": 0.00025, "output": 0.00125}
            },
            "qwen": {
                "qwen-turbo": {"input": 0.0008, "output": 0.002},
                "qwen-plus": {"input": 0.002, "output": 0.006},
                "qwen-max": {"input": 0.012, "output": 0.012}
            },
            "deepseek": {
                "deepseek-chat": {"input": 0.00014, "output": 0.00028},
                "deepseek-coder": {"input": 0.00014, "output": 0.00028}
            }
        }
    
    def _load_data(self) -> List[Dict[str, Any]]:
        """Load cost data from storage"""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _save_data(self):
        """Save cost data to storage"""
        try:
            with open(self.storage_path, 'w') as f:
                json.dump(self.cost_data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving cost data: {e}")
    
    def track_usage(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Track API usage and calculate cost
        
        Args:
            provider: LLM provider name
            model: Model name
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            metadata: Optional metadata
        """
        cost = self._calculate_cost(provider, model, input_tokens, output_tokens)
        
        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "provider": provider,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "cost": cost,
            "metadata": metadata or {}
        }
        
        self.cost_data.append(entry)
        self._save_data()
    
    def _calculate_cost(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:
        """Calculate cost based on pricing"""
        if provider not in self.pricing:
            return 0.0
        
        if model not in self.pricing[provider]:
            return 0.0
        
        pricing = self.pricing[provider][model]
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        
        return input_cost + output_cost
    
    def get_total_cost(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None
    ) -> float:
        """
        Get total cost for a time period
        
        Args:
            start_date: Start date filter
            end_date: End date filter
            provider: Provider filter
            model: Model filter
            
        Returns:
            Total cost
        """
        filtered_data = self._filter_data(start_date, end_date, provider, model)
        return sum(entry["cost"] for entry in filtered_data)
    
    def get_usage_stats(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get usage statistics
        
        Args:
            start_date: Start date filter
            end_date: End date filter
            
        Returns:
            Usage statistics
        """
        filtered_data = self._filter_data(start_date, end_date)
        
        if not filtered_data:
            return {
                "total_cost": 0.0,
                "total_requests": 0,
                "total_tokens": 0,
                "by_provider": {},
                "by_model": {}
            }
        
        total_cost = sum(entry["cost"] for entry in filtered_data)
        total_requests = len(filtered_data)
        total_tokens = sum(entry["total_tokens"] for entry in filtered_data)
        
        by_provider = defaultdict(lambda: {"cost": 0.0, "requests": 0, "tokens": 0})
        by_model = defaultdict(lambda: {"cost": 0.0, "requests": 0, "tokens": 0})
        
        for entry in filtered_data:
            provider = entry["provider"]
            model = entry["model"]
            
            by_provider[provider]["cost"] += entry["cost"]
            by_provider[provider]["requests"] += 1
            by_provider[provider]["tokens"] += entry["total_tokens"]
            
            by_model[model]["cost"] += entry["cost"]
            by_model[model]["requests"] += 1
            by_model[model]["tokens"] += entry["total_tokens"]
        
        return {
            "total_cost": total_cost,
            "total_requests": total_requests,
            "total_tokens": total_tokens,
            "by_provider": dict(by_provider),
            "by_model": dict(by_model)
        }
    
    def _filter_data(
        self,
        start_date: Optional[datetime],
        end_date: Optional[datetime],
        provider: Optional[str] = None,
        model: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Filter cost data by criteria"""
        filtered = self.cost_data
        
        if start_date:
            filtered = [e for e in filtered if datetime.fromisoformat(e["timestamp"]) >= start_date]
        
        if end_date:
            filtered = [e for e in filtered if datetime.fromisoformat(e["timestamp"]) <= end_date]
        
        if provider:
            filtered = [e for e in filtered if e["provider"] == provider]
        
        if model:
            filtered = [e for e in filtered if e["model"] == model]
        
        return filtered
    
    def get_daily_costs(
        self,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Get daily cost breakdown
        
        Args:
            days: Number of days to analyze
            
        Returns:
            List of daily cost summaries
        """
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        daily_costs = defaultdict(float)
        daily_tokens = defaultdict(int)
        
        for entry in self._filter_data(start_date, end_date):
            date = datetime.fromisoformat(entry["timestamp"]).date()
            daily_costs[date] += entry["cost"]
            daily_tokens[date] += entry["total_tokens"]
        
        result = []
        for i in range(days):
            date = (end_date - timedelta(days=i)).date()
            result.append({
                "date": date.isoformat(),
                "cost": daily_costs.get(date, 0.0),
                "tokens": daily_tokens.get(date, 0)
            })
        
        return sorted(result, key=lambda x: x["date"])
