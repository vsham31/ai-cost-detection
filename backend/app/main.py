"""
FastAPI Main Application
Multi-Modal AI Cost Detection System
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.config import APP_ENV, DEBUG
from app.routes import cost, predict, optimize
from app.services.cost_calculator import cost_engine
from app.services.modality_detector import modality_detector
from app.services.prediction import prediction_engine
from app.services.optimizer import optimization_engine


# Initialize FastAPI app
app = FastAPI(
    title="AI Cost Detection System",
    description="Multi-modal AI API cost tracker and optimizer",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health Check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "environment": APP_ENV,
        "debug": DEBUG,
    }


# Diagnostic endpoint
@app.get("/api/v1/info")
async def get_system_info():
    """Get system information and available providers"""
    return {
        "system": "AI Cost Detection",
        "version": "1.0.0",
        "environment": APP_ENV,
        "providers": list(cost_engine.rate_cards.keys()),
        "models": {
            provider: list(models.keys())
            for provider, models in cost_engine.rate_cards.items()
        },
    }


# Homepage/Welcome Route
@app.get("/")
async def root():
    """Welcome endpoint with API documentation links"""
    return {
        "message": "🧠 Welcome to AI Cost Detection System",
        "version": "1.0.0",
        "features": [
            "Real-time cost calculation for multiple LLM providers",
            "Cost prediction and trend analysis",
            "Intelligent model recommendations",
            "Multi-modal support (text, image, audio, video)",
            "Budget tracking and anomaly detection",
        ],
        "quick_start": {
            "calculate_cost": "/api/v1/cost/calculate",
            "predict_spending": "/api/v1/predict/monthly-spend",
            "get_recommendations": "/api/v1/optimize/recommend",
            "api_documentation": "/docs",
        },
        "providers_supported": list(cost_engine.rate_cards.keys()),
    }


# Include routers
app.include_router(cost.router)
app.include_router(predict.router)
app.include_router(optimize.router)


# Error handlers
@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


# Ready-to-use demo endpoints
@app.get("/api/v1/demo/compare-gpt-4")
async def demo_compare_gpt4():
    """Demo: Compare costs for GPT-4o vs Claude Opus"""
    try:
        openai_cost = cost_engine.calculate_cost(
            provider="openai",
            model="gpt-4o",
            input_tokens=1000,
            output_tokens=500,
        )
        
        claude_cost = cost_engine.calculate_cost(
            provider="anthropic",
            model="claude-3-opus",
            input_tokens=1000,
            output_tokens=500,
        )
        
        return {
            "comparison": {
                "openai_gpt4o": {
                    "cost_usd": openai_cost["total_cost_usd"],
                    "cost_inr": openai_cost["total_cost_inr"],
                },
                "anthropic_claude": {
                    "cost_usd": claude_cost["total_cost_usd"],
                    "cost_inr": claude_cost["total_cost_inr"],
                },
            },
            "savings": {
                "amount_usd": openai_cost["total_cost_usd"] - claude_cost["total_cost_usd"],
                "percentage": round(
                    ((openai_cost["total_cost_usd"] - claude_cost["total_cost_usd"]) / openai_cost["total_cost_usd"]) * 100,
                    2
                ),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/demo/cheapest-model")
async def demo_cheapest_model():
    """Demo: Find cheapest model for common task"""
    try:
        input_tokens = 1000
        output_tokens = 500
        
        cheapest = cost_engine.find_cheapest_model(input_tokens, output_tokens)
        
        return {
            "task": "Process 1000 tokens and generate 500 tokens response",
            "cheapest_option": {
                "provider": cheapest[0],
                "model": cheapest[1],
                "cost_usd": cheapest[2],
                "cost_inr": cheapest[3],
            },
            "monthly_estimate": {
                "requests": 1000,
                "monthly_cost_usd": cheapest[2] * 1000,
                "monthly_cost_inr": cheapest[3] * 1000,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/demo/spending-prediction")
async def demo_spending_prediction():
    """Demo: Predict monthly spending from sample data"""
    try:
        # Sample spending data (last 7 days)
        historical_costs = [100, 105, 103, 110, 115, 112, 118]
        
        forecast, confidence, methods = prediction_engine.ensemble_forecast(
            historical_costs, forecast_periods=30
        )
        
        trend_direction, trend_percent = prediction_engine.calculate_trend(historical_costs)
        
        return {
            "historical_days": 7,
            "historical_costs_usd": historical_costs,
            "predicted_30_day_spend_usd": round(sum(forecast), 2),
            "predicted_30_day_spend_inr": round(sum(forecast) * 83.5, 2),
            "confidence": round(confidence, 3),
            "trend": trend_direction,
            "trend_percentage": round(trend_percent, 2),
            "method_confidences": {k: round(v, 3) for k, v in methods.items()},
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/demo/task-recommendation")
async def demo_task_recommendation():
    """Demo: Get model recommendation for a task"""
    try:
        recommendation = optimization_engine.recommend_model(
            task_description="Image analysis and content moderation",
            quality_requirement="high",
        )
        
        return recommendation
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=DEBUG,
        log_level="info",
    )
