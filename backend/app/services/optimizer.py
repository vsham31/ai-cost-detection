"""
Optimization and Recommendation Engine
Recommends optimal models based on cost, quality, and performance requirements
"""

from typing import List, Dict, Tuple
from app.services.cost_calculator import cost_engine


class OptimizationEngine:
    """
    Intelligent model selection and cost optimization
    """
    
    # Model quality scores (0-10 scale)
    MODEL_QUALITY_SCORES = {
        "openai": {
            "gpt-4o": 9.5,           # Very high quality, multimodal
            "gpt-4-turbo": 9.0,      # High quality, fast
            "gpt-3.5-turbo": 7.5,    # Good quality, fastest
        },
        "anthropic": {
            "claude-3-opus": 9.2,    # Very high quality
            "claude-3-sonnet": 8.5,  # High quality, balanced
            "claude-3-haiku": 7.0,   # Good quality, fastest
        },
        "google": {
            "gemini-1.5-pro": 8.8,   # High quality, multimodal
            "gemini-1.5-flash": 7.8, # Good quality, fast
            "gemini-pro": 7.0,       # Good quality, cheapest
        },
        "cohere": {
            "command": 7.2,          # Decent quality
        },
    }
    
    # Model speed scores (0-10 scale, higher = faster)
    MODEL_SPEED_SCORES = {
        "openai": {
            "gpt-4o": 8.0,
            "gpt-4-turbo": 8.5,
            "gpt-3.5-turbo": 9.5,
        },
        "anthropic": {
            "claude-3-opus": 7.5,
            "claude-3-sonnet": 8.5,
            "claude-3-haiku": 9.5,
        },
        "google": {
            "gemini-1.5-pro": 8.0,
            "gemini-1.5-flash": 9.0,
            "gemini-pro": 9.8,
        },
        "cohere": {
            "command": 8.5,
        },
    }
    
    # Task-to-model affinity (which models are best for which tasks)
    TASK_AFFINITY = {
        "code_generation": {
            "openai/gpt-4o": 0.95,
            "anthropic/claude-3-opus": 0.93,
            "google/gemini-1.5-pro": 0.85,
        },
        "summarization": {
            "anthropic/claude-3-opus": 0.95,
            "openai/gpt-4o": 0.92,
            "google/gemini-1.5-pro": 0.88,
        },
        "sentiment_analysis": {
            "openai/gpt-3.5-turbo": 0.90,
            "anthropic/claude-3-sonnet": 0.88,
            "google/gemini-1.5-flash": 0.85,
        },
        "translation": {
            "anthropic/claude-3-opus": 0.92,
            "openai/gpt-4o": 0.90,
            "google/gemini-1.5-pro": 0.88,
        },
        "image_analysis": {
            "openai/gpt-4o": 0.98,
            "google/gemini-1.5-pro": 0.95,
            "anthropic/claude-3-opus": 0.90,
        },
        "customer_support": {
            "anthropic/claude-3-sonnet": 0.92,
            "openai/gpt-4o": 0.90,
            "google/gemini-1.5-flash": 0.85,
        },
        "generic": {
            "openai/gpt-4o": 0.85,
            "anthropic/claude-3-opus": 0.85,
            "google/gemini-1.5-pro": 0.80,
        }
    }
    
    @staticmethod
    def recommend_model(
        task_description: str,
        input_tokens: int = 1000,
        output_tokens: int = 500,
        quality_requirement: str = "medium",  # low, medium, high
        budget_limit: float = None,
        speed_requirement: str = "normal",  # fast, normal, slow (doesn't matter)
    ) -> Dict:
        """
        Recommend the best model for a given task
        
        Args:
            task_description: Description of what the model will do
            input_tokens: Average input tokens per request
            output_tokens: Average output tokens per response
            quality_requirement: "low", "medium", "high"
            budget_limit: Maximum cost per request in USD (optional)
            speed_requirement: "fast", "normal"
        
        Returns:
            {
                "recommended": [provider, model, cost_usd, quality_score],
                "alternatives": [...]
            }
        """
        
        # Quality thresholds
        quality_thresholds = {
            "low": 7.0,
            "medium": 8.0,
            "high": 8.5,
        }
        min_quality = quality_thresholds.get(quality_requirement, 8.0)
        
        # Find relevant task category
        task_key = "generic"
        task_lower = task_description.lower()
        for key in OptimizationEngine.TASK_AFFINITY.keys():
            if key.replace("_", " ") in task_lower or key in task_lower:
                task_key = key
                break
        
        affinity_map = OptimizationEngine.TASK_AFFINITY.get(task_key, {})
        
        # Score all models
        scored_models = []
        
        for provider, models in OptimizationEngine.MODEL_QUALITY_SCORES.items():
            for model, quality_score in models.items():
                # Check if quality meets minimum requirement
                if quality_score < min_quality:
                    continue
                
                # Calculate cost
                try:
                    cost_data = cost_engine.calculate_cost(
                        provider=provider,
                        model=model,
                        input_tokens=input_tokens,
                        output_tokens=output_tokens,
                    )
                    cost_usd = cost_data['total_cost_usd']
                except:
                    continue
                
                # Check budget limit
                if budget_limit and cost_usd > budget_limit:
                    continue
                
                # Get speed score
                speed_score = OptimizationEngine.MODEL_SPEED_SCORES[provider][model]
                
                # Get task affinity
                model_key = f"{provider}/{model}"
                task_affinity = affinity_map.get(model_key, 0.7)
                
                # Calculate composite score
                # Weights: quality (40%), cost efficiency (30%), speed (20%), task affinity (10%)
                quality_normalized = quality_score / 10.0
                cost_efficiency = 1.0 / (1.0 + cost_usd)  # Inverse relationship
                speed_normalized = speed_score / 10.0
                
                composite_score = (
                    quality_normalized * 0.40 +
                    cost_efficiency * 0.30 +
                    speed_normalized * 0.20 +
                    task_affinity * 0.10
                )
                
                scored_models.append({
                    "provider": provider,
                    "model": model,
                    "cost_usd": round(cost_usd, 4),
                    "quality_score": quality_score,
                    "speed_score": speed_score,
                    "task_affinity": task_affinity,
                    "composite_score": composite_score,
                })
        
        # Sort by composite score
        scored_models.sort(key=lambda x: x["composite_score"], reverse=True)
        
        if not scored_models:
            return {"error": f"No models found meeting criteria: quality >= {min_quality}"}
        
        # Prepare response
        primary = scored_models[0]
        alternatives = scored_models[1:3]  # Top 2 alternatives
        
        # Calculate savings potential
        if len(scored_models) > 1:
            most_expensive = max(scored_models, key=lambda x: x["cost_usd"])
            savings_percent = ((most_expensive["cost_usd"] - primary["cost_usd"]) / most_expensive["cost_usd"]) * 100
        else:
            savings_percent = 0
        
        return {
            "primary_recommendation": {
                "provider": primary["provider"],
                "model": primary["model"],
                "cost_usd": primary["cost_usd"],
                "cost_inr": round(primary["cost_usd"] * 83.5, 2),
                "quality_score": primary["quality_score"],
                "speed_score": primary["speed_score"],
                "composite_score": round(primary["composite_score"], 3),
                "reasoning": f"Best choice for {task_key.replace('_', ' ')} - balances quality ({primary['quality_score']}/10), cost (${primary['cost_usd']:.4f}), and speed ({primary['speed_score']}/10)",
            },
            "alternatives": [
                {
                    "provider": alt["provider"],
                    "model": alt["model"],
                    "cost_usd": alt["cost_usd"],
                    "quality_score": alt["quality_score"],
                    "trade_off": f"${abs(alt['cost_usd'] - primary['cost_usd']):.4f} {'more' if alt['cost_usd'] > primary['cost_usd'] else 'less'} expensive, {alt['quality_score'] - primary['quality_score']:+.1f} quality difference",
                }
                for alt in alternatives
            ],
            "savings_potential_usd": round(savings_percent / 100 * max(m["cost_usd"] for m in scored_models), 4),
            "task_category": task_key,
        }
    
    @staticmethod
    def compare_for_task(
        task_description: str,
        input_tokens: int = 1000,
        output_tokens: int = 500,
    ) -> List[Dict]:
        """
        Compare all models for a given task (sorted by cost)
        """
        comparisons = []
        
        for provider, models in cost_engine.rate_cards.items():
            for model in models.keys():
                try:
                    cost_data = cost_engine.calculate_cost(
                        provider=provider,
                        model=model,
                        input_tokens=input_tokens,
                        output_tokens=output_tokens,
                    )
                    quality_score = OptimizationEngine.MODEL_QUALITY_SCORES.get(
                        provider, {}
                    ).get(model, 5.0)
                    
                    comparisons.append({
                        "provider": provider,
                        "model": model,
                        "cost_usd": cost_data["total_cost_usd"],
                        "cost_inr": cost_data["total_cost_inr"],
                        "quality_score": quality_score,
                    })
                except:
                    pass
        
        # Sort by cost
        comparisons.sort(key=lambda x: x["cost_usd"])
        return comparisons


# Initialize global optimization engine
optimization_engine = OptimizationEngine()
