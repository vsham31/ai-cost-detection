"""
Core Cost Calculation Engine
Handles token counting and cost calculation for multiple LLM providers
"""

from typing import Dict, Tuple, Optional
from app.config import LLM_RATE_CARDS, USD_TO_INR
from app.models.schemas import ProviderEnum, ModalityEnum


class CostCalculationEngine:
    """
    Multi-provider cost calculation engine
    Supports: OpenAI, Anthropic, Google, Cohere
    Modalities: Text, Image, Audio, Video
    """
    
    def __init__(self):
        self.rate_cards = LLM_RATE_CARDS
        self.usd_to_inr = USD_TO_INR
    
    def calculate_cost(
        self,
        provider: str,
        model: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        modality: str = "text",
        input_count: int = 0,  # for images
    ) -> Dict[str, float]:
        """
        Calculate cost for an LLM API call
        
        Args:
            provider: "openai", "anthropic", "google", "cohere"
            model: Model name (e.g., "gpt-4o", "claude-3-opus")
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            modality: "text", "image", "audio", "video"
            input_count: Number of images (for vision models)
        
        Returns:
            {
                "input_cost_usd": float,
                "output_cost_usd": float,
                "total_cost_usd": float,
                "total_cost_inr": float,
                "breakdown": {...}
            }
        """
        
        # Validate provider and model
        if provider not in self.rate_cards:
            raise ValueError(f"Provider '{provider}' not found. Available: {list(self.rate_cards.keys())}")
        
        provider_models = self.rate_cards[provider]
        if model not in provider_models:
            raise ValueError(f"Model '{model}' not found for provider '{provider}'. Available: {list(provider_models.keys())}")
        
        rates = provider_models[model]
        input_cost_usd = 0.0
        output_cost_usd = 0.0
        vision_cost_usd = 0.0
        
        # Calculate input cost
        if input_tokens > 0:
            input_cost_usd = (input_tokens / 1_000_000) * rates.get("input", 0)
        
        # Calculate output cost
        if output_tokens > 0:
            output_cost_usd = (output_tokens / 1_000_000) * rates.get("output", 0)
        
        # Calculate vision cost (if applicable)
        if modality == "image" and input_count > 0:
            vision_cost_per_image = rates.get("vision_input", 0)
            if vision_cost_per_image > 0:
                vision_cost_usd = vision_cost_per_image * input_count
        
        # Total cost
        total_cost_usd = input_cost_usd + output_cost_usd + vision_cost_usd
        total_cost_inr = total_cost_usd * self.usd_to_inr
        
        return {
            "provider": provider,
            "model": model,
            "modality": modality,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "vision_images": input_count,
            "breakdown": {
                "input_cost_usd": round(input_cost_usd, 6),
                "output_cost_usd": round(output_cost_usd, 6),
                "vision_cost_usd": round(vision_cost_usd, 6),
            },
            "total_cost_usd": round(total_cost_usd, 6),
            "total_cost_inr": round(total_cost_inr, 2),
        }
    
    def estimate_tokens_for_text(self, text: str, provider: str = "openai") -> int:
        """
        Rough estimation of tokens for given text
        Uses approximate ratio: 1 token ≈ 4 characters for English
        For more accuracy, use provider-specific tokenizers
        """
        # Average: 1 token ≈ 4 characters in English
        estimated_tokens = len(text) // 4
        return max(1, estimated_tokens)
    
    def compare_models(
        self,
        input_tokens: int,
        output_tokens: int = 0,
        modality: str = "text"
    ) -> Dict[str, Dict]:
        """
        Compare costs across all available models
        
        Returns:
            {
                "openai": {"gpt-4o": {...}, "gpt-4-turbo": {...}},
                "anthropic": {...},
                ...
            }
        """
        comparison = {}
        
        for provider, models in self.rate_cards.items():
            comparison[provider] = {}
            
            for model in models.keys():
                try:
                    cost_data = self.calculate_cost(
                        provider=provider,
                        model=model,
                        input_tokens=input_tokens,
                        output_tokens=output_tokens,
                        modality=modality,
                    )
                    comparison[provider][model] = {
                        "cost_usd": cost_data["total_cost_usd"],
                        "cost_inr": cost_data["total_cost_inr"],
                    }
                except Exception as e:
                    print(f"Error calculating cost for {provider}/{model}: {e}")
        
        return comparison
    
    def find_cheapest_model(
        self,
        input_tokens: int,
        output_tokens: int = 0,
    ) -> Tuple[str, str, float, float]:
        """
        Find the cheapest model for given token count
        
        Returns: (provider, model, cost_usd, cost_inr)
        """
        comparison = self.compare_models(input_tokens, output_tokens)
        
        cheapest = {"cost_usd": float('inf'), "provider": None, "model": None, "cost_inr": None}
        
        for provider, models in comparison.items():
            for model, costs in models.items():
                if costs["cost_usd"] < cheapest["cost_usd"]:
                    cheapest = {
                        "cost_usd": costs["cost_usd"],
                        "cost_inr": costs["cost_inr"],
                        "provider": provider,
                        "model": model,
                    }
        
        return (cheapest["provider"], cheapest["model"], cheapest["cost_usd"], cheapest["cost_inr"])
    
    def estimate_monthly_cost(
        self,
        provider: str,
        model: str,
        daily_requests: int,
        avg_input_tokens_per_request: int,
        avg_output_tokens_per_request: int,
    ) -> Dict[str, float]:
        """
        Estimate monthly cost based on usage patterns
        """
        monthly_requests = daily_requests * 30
        total_input_tokens = monthly_requests * avg_input_tokens_per_request
        total_output_tokens = monthly_requests * avg_output_tokens_per_request
        
        cost_data = self.calculate_cost(
            provider=provider,
            model=model,
            input_tokens=total_input_tokens,
            output_tokens=total_output_tokens,
        )
        
        return {
            "monthly_requests": monthly_requests,
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "monthly_cost_usd": cost_data["total_cost_usd"],
            "monthly_cost_inr": cost_data["total_cost_inr"],
            "daily_cost_usd": cost_data["total_cost_usd"] / 30,
            "daily_cost_inr": cost_data["total_cost_inr"] / 30,
        }


# Initialize global cost calculator
cost_engine = CostCalculationEngine()
