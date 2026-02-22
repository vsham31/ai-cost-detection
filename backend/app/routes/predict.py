"""
Prediction and Forecasting API Routes
Handles /api/v1/predict/* endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import List
from app.models.schemas import PredictionResponse, TrendAnalysisResponse
from app.services.prediction import prediction_engine
from datetime import datetime

router = APIRouter(prefix="/api/v1/predict", tags=["Prediction"])


@router.post("/monthly-spend")
async def predict_monthly_spend(
    historical_costs: List[float],
    method: str = "ensemble"
):
    """
    Predict monthly spending based on historical data
    
    Methods:
    - linear: Linear regression trend
    - moving_average: Moving average forecast
    - exponential: Exponential smoothing
    - ensemble: Combination of all methods (recommended)
    
    Example:
    ```json
    {
        "historical_costs": [100, 105, 110, 115, 120],
        "method": "ensemble"
    }
    ```
    """
    try:
        if not historical_costs or len(historical_costs) < 2:
            raise ValueError("At least 2 historical cost data points required")
        
        if method == "linear":
            forecast, confidence = prediction_engine.simple_linear_trend(
                historical_costs, forecast_periods=30
            )
        elif method == "moving_average":
            forecast, confidence = prediction_engine.moving_average_forecast(
                historical_costs, forecast_periods=30
            )
        elif method == "exponential":
            forecast, confidence = prediction_engine.exponential_smoothing(
                historical_costs, forecast_periods=30
            )
        elif method == "ensemble":
            forecast, confidence, methods = prediction_engine.ensemble_forecast(
                historical_costs, forecast_periods=30
            )
            method_details = {
                f"{m}_confidence": c for m, c in methods.items()
            }
        else:
            raise ValueError(f"Unknown method: {method}")
        
        # Calculate prediction summary
        predicted_spend = sum(forecast) if forecast else 0
        
        # Get trend
        trend_direction, trend_percent = prediction_engine.calculate_trend(historical_costs)
        
        response = {
            "predicted_monthly_spend_usd": round(predicted_spend, 2),
            "predicted_monthly_spend_inr": round(predicted_spend * 83.5, 2),
            "confidence": round(confidence, 3),
            "method": method,
            "trend": trend_direction,
            "trend_percentage": round(trend_percent, 2),
            "daily_average_usd": round(predicted_spend / 30, 2),
            "forecast_period_days": 30,
        }
        
        if method == "ensemble":
            response["method_details"] = method_details
        
        return response
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/trend-analysis")
async def analyze_spending_trend(
    historical_costs: List[float],
):
    """
    Analyze spending trend from historical data
    
    Returns trend direction and percentage change
    """
    try:
        if len(historical_costs) < 2:
            raise ValueError("At least 2 data points required")
        
        trend_direction, trend_percent = prediction_engine.calculate_trend(historical_costs)
        
        # Create data points for visualization
        data_points = [
            {
                "day": i + 1,
                "cost_usd": cost,
            }
            for i, cost in enumerate(historical_costs)
        ]
        
        return {
            "trend": trend_direction,
            "trend_percentage": round(trend_percent, 2),
            "data_points": data_points,
            "average_cost": round(sum(historical_costs) / len(historical_costs), 2),
            "min_cost": min(historical_costs),
            "max_cost": max(historical_costs),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/detect-anomaly")
async def detect_spending_anomaly(
    historical_costs: List[float],
    current_cost: float,
    sensitivity: float = 2.0,
):
    """
    Detect if current spending is anomalous
    
    sensitivity: Standard deviations (default: 2.0 = 95% confidence level)
    - 1.0 = 68% confidence
    - 2.0 = 95% confidence
    - 3.0 = 99.7% confidence
    """
    try:
        if len(historical_costs) < 2:
            raise ValueError("At least 2 historical data points required")
        
        is_anomaly, z_score = prediction_engine.detect_anomaly(
            historical_costs,
            current_cost,
            sensitivity
        )
        
        return {
            "is_anomaly": is_anomaly,
            "z_score": round(z_score, 2),
            "severity": "critical" if abs(z_score) > 3 else "warning" if is_anomaly else "normal",
            "message": (
                f"Current cost (${current_cost:.2f}) is {abs(z_score):.1f}σ from mean - "
                f"{'ANOMALOUS' if is_anomaly else 'within normal range'}"
            ),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
