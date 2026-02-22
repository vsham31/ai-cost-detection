"""
Optimization and Recommendation API Routes
Handles /api/v1/optimize/* endpoints
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import OptimizationRequest, OptimizationResponse
from app.services.optimizer import optimization_engine

router = APIRouter(prefix="/api/v1/optimize", tags=["Optimization"])


@router.post("/recommend")
async def recommend_model(request: OptimizationRequest):
    """
    Get model recommendations for a specific task
    
    Example:
    ```json
    {
        "task_description": "Analyze customer sentiment from reviews",
        "quality_requirement": "high",
        "budget_limit": 0.01
    }
    ```
    
    Quality requirements:
    - low: >= 7.0 score (faster, cheaper)
    - medium: >= 8.0 score (balanced)
    - high: >= 8.5 score (best quality)
    """
    try:
        recommendation = optimization_engine.recommend_model(
            task_description=request.task_description,
            input_tokens=1000,  # Default estimate
            output_tokens=500,   # Default estimate
            quality_requirement=request.quality_requirement,
            budget_limit=request.budget_limit,
        )
        
        if "error" in recommendation:
            raise HTTPException(status_code=400, detail=recommendation["error"])
        
        return recommendation
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/compare-for-task")
async def compare_models_for_task(
    task_description: str,
    input_tokens: int = 1000,
    output_tokens: int = 500,
):
    """
    Compare all models for a specific task (sorted by cost)
    """
    try:
        comparisons = optimization_engine.compare_for_task(
            task_description=task_description,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        
        return {
            "task": task_description,
            "models": comparisons,
            "cheapest": comparisons[0] if comparisons else None,
            "best_quality": sorted(comparisons, key=lambda x: x["quality_score"], reverse=True)[0] if comparisons else None,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bulk-recommend")
async def bulk_recommend(tasks: list):
    """
    Get recommendations for multiple tasks at once
    
    Example:
    ```json
    {
        "tasks": [
            {
                "description": "Code generation",
                "quality_requirement": "high"
            },
            {
                "description": "Customer support chatbot",
                "quality_requirement": "medium"
            }
        ]
    }
    ```
    """
    try:
        results = []
        for task in tasks:
            recommendation = optimization_engine.recommend_model(
                task_description=task.get("description", ""),
                quality_requirement=task.get("quality_requirement", "medium"),
            )
            
            if "error" not in recommendation:
                results.append({
                    "task": task.get("description"),
                    "recommendation": recommendation["primary_recommendation"],
                })
        
        return {"recommendations": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
