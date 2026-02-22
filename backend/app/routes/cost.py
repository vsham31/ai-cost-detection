"""
Cost Calculation API Routes
Handles /api/v1/cost/* endpoints
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import (
    CostCalculationRequest,
    CostCalculationResponse,
    ComparisonResponse,
    ComparisonItem,
)
from app.services.cost_calculator import cost_engine
from app.services.modality_detector import modality_detector

router = APIRouter(prefix="/api/v1/cost", tags=["Cost Calculation"])


@router.post("/calculate", response_model=CostCalculationResponse)
async def calculate_cost(request: CostCalculationRequest):
    """
    Calculate cost for an LLM API call
    
    Example:
    ```json
    {
        "provider": "openai",
        "model": "gpt-4o",
        "input_tokens": 1500,
        "output_tokens": 800
    }
    ```
    """
    try:
        result = cost_engine.calculate_cost(
            provider=request.provider,
            model=request.model,
            input_tokens=request.input_tokens,
            output_tokens=request.output_tokens,
            modality=request.modality,
            input_count=request.input_count,
        )
        
        return CostCalculationResponse(
            provider=result["provider"],
            model=result["model"],
            input_tokens=result["input_tokens"],
            output_tokens=result["output_tokens"],
            cost_usd=result["total_cost_usd"],
            cost_inr=result["total_cost_inr"],
            breakdown=result["breakdown"],
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare")
async def compare_models(request: CostCalculationRequest):
    """
    Compare costs across all available models
    """
    try:
        comparison = cost_engine.compare_models(
            input_tokens=request.input_tokens,
            output_tokens=request.output_tokens,
            modality=request.modality,
        )
        
        # Format response
        items = []
        for provider, models in comparison.items():
            for model, costs in models.items():
                items.append({
                    "provider": provider,
                    "model": model,
                    "cost_usd": costs["cost_usd"],
                    "cost_inr": costs["cost_inr"],
                })
        
        # Sort by cost
        items.sort(key=lambda x: x["cost_usd"])
        
        return {
            "cheapest": items[0] if items else None,
            "all": items,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cheapest")
async def find_cheapest_model(
    input_tokens: int,
    output_tokens: int = 0,
):
    """
    Find the cheapest model for given token count
    """
    try:
        provider, model, cost_usd, cost_inr = cost_engine.find_cheapest_model(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        
        return {
            "provider": provider,
            "model": model,
            "cost_usd": cost_usd,
            "cost_inr": cost_inr,
            "token_count": input_tokens + output_tokens,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/estimate-monthly")
async def estimate_monthly_cost(
    provider: str,
    model: str,
    daily_requests: int,
    avg_input_tokens: int,
    avg_output_tokens: int,
):
    """
    Estimate monthly cost based on usage patterns
    
    Example:
    - provider: "openai"
    - model: "gpt-4o"
    - daily_requests: 100
    - avg_input_tokens: 1000
    - avg_output_tokens: 500
    """
    try:
        result = cost_engine.estimate_monthly_cost(
            provider=provider,
            model=model,
            daily_requests=daily_requests,
            avg_input_tokens_per_request=avg_input_tokens,
            avg_output_tokens_per_request=avg_output_tokens,
        )
        
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/estimate-tokens")
async def estimate_tokens_from_text(text: str, provider: str = "openai"):
    """
    Estimate token count from text (rough approximation)
    
    Note: For exact counts, use provider-specific tokenizers
    """
    try:
        tokens = cost_engine.estimate_tokens_for_text(text, provider)
        return {
            "text_length": len(text),
            "estimated_tokens": tokens,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
