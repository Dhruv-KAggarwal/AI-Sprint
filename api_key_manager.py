import os
import random
import logging
from typing import Optional, Dict, Any, List
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class APIKeyManager:
    """Manages multiple Gemini API keys for load distribution"""
    
    def __init__(self):
        self.config = Config()
        self.api_keys = self._load_api_keys()
        self.usage_stats = {
            "GEMINI_API_KEY_1": {"calls": 0, "last_used": None},
            "GEMINI_API_KEY_2": {"calls": 0, "last_used": None},
            "GEMINI_API_KEY_3": {"calls": 0, "last_used": None},
            "GEMINI_API_KEY": {"calls": 0, "last_used": None}
        }
    
    def _load_api_keys(self) -> Dict[str, Optional[str]]:
        """Load all available API keys"""
        return {
            "GEMINI_API_KEY_1": self.config.GEMINI_API_KEY_1,
            "GEMINI_API_KEY_2": self.config.GEMINI_API_KEY_2,
            "GEMINI_API_KEY_3": self.config.GEMINI_API_KEY_3,
            "GEMINI_API_KEY": self.config.GEMINI_API_KEY
        }
    
    def get_api_key_for_task(self, task_type: str) -> Optional[str]:
        """Get appropriate API key for specific task type"""
        from datetime import datetime
        
        # Get preferred key for task type
        preferred_key_name = self.config.API_KEY_USAGE.get(task_type, "fallback")
        
        # Check if preferred key is available
        preferred_key = self.api_keys.get(preferred_key_name)
        if preferred_key:
            self._update_usage_stats(preferred_key_name)
            logger.info(f"Using {preferred_key_name} for {task_type}")
            return preferred_key
        
        # Fallback to any available key
        available_keys = {name: key for name, key in self.api_keys.items() if key}
        
        if not available_keys:
            logger.error("No API keys available")
            return None
        
        # Choose key with least usage
        least_used_key = min(available_keys.keys(), key=lambda k: self.usage_stats[k]["calls"])
        self._update_usage_stats(least_used_key)
        
        logger.info(f"Using {least_used_key} (fallback) for {task_type}")
        return available_keys[least_used_key]
    
    def get_balanced_api_key(self) -> Optional[str]:
        """Get API key with balanced usage"""
        available_keys = {name: key for name, key in self.api_keys.items() if key}
        
        if not available_keys:
            logger.error("No API keys available")
            return None
        
        # Choose key with least usage
        least_used_key = min(available_keys.keys(), key=lambda k: self.usage_stats[k]["calls"])
        self._update_usage_stats(least_used_key)
        
        logger.info(f"Using {least_used_key} (balanced)")
        return available_keys[least_used_key]
    
    def get_random_api_key(self) -> Optional[str]:
        """Get random API key for load distribution"""
        available_keys = {name: key for name, key in self.api_keys.items() if key}
        
        if not available_keys:
            logger.error("No API keys available")
            return None
        
        # Choose random key
        random_key_name = random.choice(list(available_keys.keys()))
        self._update_usage_stats(random_key_name)
        
        logger.info(f"Using {random_key_name} (random)")
        return available_keys[random_key_name]
    
    def _update_usage_stats(self, key_name: str):
        """Update usage statistics for API key"""
        from datetime import datetime
        
        if key_name in self.usage_stats:
            self.usage_stats[key_name]["calls"] += 1
            self.usage_stats[key_name]["last_used"] = datetime.now().isoformat()
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get current usage statistics"""
        return {
            "api_keys": self.api_keys,
            "usage_stats": self.usage_stats,
            "available_keys": len([k for k in self.api_keys.values() if k]),
            "total_calls": sum(stats["calls"] for stats in self.usage_stats.values())
        }
    
    def reset_usage_stats(self):
        """Reset usage statistics"""
        for key_name in self.usage_stats:
            self.usage_stats[key_name]["calls"] = 0
            self.usage_stats[key_name]["last_used"] = None
        logger.info("Usage statistics reset")
    
    def validate_api_keys(self) -> Dict[str, bool]:
        """Validate all API keys"""
        validation_results = {}
        
        for key_name, key_value in self.api_keys.items():
            if key_value:
                try:
                    # Simple validation - check if key has expected format
                    if len(key_value) > 20 and key_value.startswith("AI"):
                        validation_results[key_name] = True
                    else:
                        validation_results[key_name] = False
                        logger.warning(f"Invalid format for {key_name}")
                except Exception as e:
                    validation_results[key_name] = False
                    logger.error(f"Error validating {key_name}: {str(e)}")
            else:
                validation_results[key_name] = False
                logger.warning(f"No value for {key_name}")
        
        return validation_results
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get health status of API key system"""
        validation_results = self.validate_api_keys()
        usage_stats = self.get_usage_stats()
        
        return {
            "status": "healthy" if any(validation_results.values()) else "unhealthy",
            "available_keys": sum(validation_results.values()),
            "total_keys": len(validation_results),
            "validation_results": validation_results,
            "usage_stats": usage_stats,
            "recommendations": self._get_recommendations(validation_results, usage_stats)
        }
    
    def _get_recommendations(self, validation_results: Dict[str, bool], 
                           usage_stats: Dict[str, Any]) -> List[str]:
        """Get recommendations for API key management"""
        recommendations = []
        
        # Check if any keys are available
        if not any(validation_results.values()):
            recommendations.append("No valid API keys found. Please check your environment variables.")
            return recommendations
        
        # Check for unbalanced usage
        calls_per_key = {name: stats["calls"] for name, stats in usage_stats["usage_stats"].items() 
                        if validation_results.get(name, False)}
        
        if calls_per_key:
            max_calls = max(calls_per_key.values())
            min_calls = min(calls_per_key.values())
            
            if max_calls > 0 and (max_calls - min_calls) > max_calls * 0.5:
                recommendations.append("API key usage is unbalanced. Consider redistributing requests.")
        
        # Check for high usage
        total_calls = usage_stats["total_calls"]
        if total_calls > 1000:
            recommendations.append("High API usage detected. Monitor rate limits.")
        
        return recommendations
