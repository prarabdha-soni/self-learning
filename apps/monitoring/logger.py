"""
Simple Monitoring & Logging System
"""

import json
import time
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path
import os


class Logger:
    """Simple structured logger"""
    
    def __init__(self, name: str, log_dir: str = "logs"):
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.log_file = self.log_dir / f"{name}.log"
    
    def _format_log(
        self, 
        level: str, 
        message: str, 
        data: Dict = None,
        error: Exception = None
    ) -> str:
        """Format log entry as JSON"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "logger": self.name,
            "message": message,
        }
        
        if data:
            log_entry["data"] = data
        
        if error:
            log_entry["error"] = str(error)
            log_entry["error_type"] = type(error).__name__
        
        return json.dumps(log_entry)
    
    def info(self, message: str, data: Dict = None):
        """Log info level"""
        log = self._format_log("INFO", message, data)
        print(log)
        self._write_log(log)
    
    def warning(self, message: str, data: Dict = None):
        """Log warning level"""
        log = self._format_log("WARNING", message, data)
        print(log)
        self._write_log(log)
    
    def error(self, message: str, error: Exception = None, data: Dict = None):
        """Log error level"""
        log = self._format_log("ERROR", message, data, error)
        print(log)
        self._write_log(log)
    
    def debug(self, message: str, data: Dict = None):
        """Log debug level"""
        if os.getenv("DEBUG"):
            log = self._format_log("DEBUG", message, data)
            print(log)
            self._write_log(log)
    
    def _write_log(self, log: str):
        """Write log to file"""
        try:
            with open(self.log_file, "a") as f:
                f.write(log + "\n")
        except Exception as e:
            print(f"Failed to write log: {e}")


class Metrics:
    """Simple metrics collector"""
    
    def __init__(self):
        self.metrics: Dict[str, list] = {}
        self.logger = Logger("metrics")
    
    def record(self, name: str, value: float, tags: Dict = None):
        """Record a metric value"""
        if name not in self.metrics:
            self.metrics[name] = []
        
        self.metrics[name].append({
            "timestamp": datetime.utcnow().isoformat(),
            "value": value,
            "tags": tags or {}
        })
        
        self.logger.debug(f"Metric: {name}", {"value": value, "tags": tags})
    
    def get_stats(self, name: str) -> Dict[str, float]:
        """Get statistics for a metric"""
        if name not in self.metrics or not self.metrics[name]:
            return {}
        
        values = [m["value"] for m in self.metrics[name]]
        
        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "avg": sum(values) / len(values),
            "sum": sum(values)
        }
    
    def print_summary(self):
        """Print metrics summary"""
        print("\n=== Metrics Summary ===")
        for name in self.metrics:
            stats = self.get_stats(name)
            print(f"\n{name}:")
            for key, value in stats.items():
                print(f"  {key}: {value:.2f}")


class RequestMetrics:
    """Track request metrics"""
    
    def __init__(self):
        self.metrics = Metrics()
        self.logger = Logger("requests")
    
    def start_request(self, request_id: str, endpoint: str) -> Dict:
        """Start tracking a request"""
        return {
            "id": request_id,
            "endpoint": endpoint,
            "start_time": time.time(),
            "start_timestamp": datetime.utcnow().isoformat()
        }
    
    def end_request(self, request_info: Dict, status: int = 200, error: str = None):
        """End tracking a request"""
        duration = time.time() - request_info["start_time"]
        
        self.metrics.record(
            "request_latency",
            duration,
            {"endpoint": request_info["endpoint"], "status": status}
        )
        
        self.logger.info(
            f"Request completed",
            {
                "request_id": request_info["id"],
                "endpoint": request_info["endpoint"],
                "duration_ms": duration * 1000,
                "status": status,
                "error": error
            }
        )
        
        return {
            "duration": duration,
            "status": status
        }
