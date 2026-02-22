from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class ProviderEnum(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    COHERE = "cohere"


class ModalityEnum(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"


# ============ User Schemas ============
class UserBase(BaseModel):
    email: EmailStr
    name: str
    organization: str
    monthly_budget: float = 1000.0


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    api_key: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============ Cost Calculation Schemas ============
class CostCalculationRequest(BaseModel):
    provider: ProviderEnum = Field(..., description="LLM Provider")
    model: str = Field(..., description="Model name")
    modality: ModalityEnum = Field(default=ModalityEnum.TEXT)
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    input_count: int = Field(default=0, ge=0, description="Number of images for vision")


class CostCalculationResponse(BaseModel):
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    cost_inr: float
    breakdown: Dict[str, float]  # {"input_cost": x, "output_cost": y}


class CostRecordRequest(BaseModel):
    provider: ProviderEnum
    model: str
    modality: ModalityEnum
    input_tokens: int
    output_tokens: int
    cost_usd: float
    cost_inr: float
    metadata: Optional[str] = None


class CostRecordResponse(BaseModel):
    id: int
    user_id: int
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    cost_inr: float
    created_at: datetime

    class Config:
        from_attributes = True


# ============ Usage Analytics Schemas ============
class UsageStatsResponse(BaseModel):
    total_tokens_used: int
    total_cost_usd: float
    total_cost_inr: float
    average_cost_per_request: float
    most_used_model: str
    most_used_provider: str
    period: str  # "today", "week", "month"


class CostBreakdownResponse(BaseModel):
    by_provider: Dict[str, float]  # {"openai": 150.0, "anthropic": 75.0}
    by_model: Dict[str, float]
    by_modality: Dict[str, float]
    total_usd: float
    total_inr: float


# ============ Prediction Schemas ============
class PredictionRequest(BaseModel):
    period: str = Field(default="30_days", description="30_days, 90_days, 1_year")


class PredictionResponse(BaseModel):
    period: str
    predicted_spend_usd: float
    predicted_spend_inr: float
    confidence: float  # 0 to 1
    trend: str  # "increasing", "decreasing", "stable"
    model_used: str
    created_at: datetime


class TrendAnalysisResponse(BaseModel):
    period: str
    data_points: List[Dict[str, Any]]  # [{"date": "2025-02-01", "spend": 150.0}, ...]
    trend_percentage: float  # +15.5% means 15.5% increase
    forecast: List[Dict[str, Any]]


# ============ Budget Alert Schemas ============
class BudgetAlertRequest(BaseModel):
    alert_type: str  # "spending_threshold", "anomaly"
    threshold_percentage: float
    message: Optional[str] = None


class BudgetAlertResponse(BaseModel):
    id: int
    alert_type: str
    threshold_percentage: float
    is_triggered: bool
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


# ============ Optimization Schemas ============
class OptimizationRequest(BaseModel):
    task_description: str
    quality_requirement: str = Field(default="high", description="low, medium, high")
    budget_limit: Optional[float] = None


class OptimizationRecommendation(BaseModel):
    provider: str
    model: str
    estimated_cost_usd: float
    estimated_cost_inr: float
    expected_savings_percent: float
    quality_score: float  # 0 to 10
    reasoning: str
    pros: List[str]
    cons: List[str]


class OptimizationResponse(BaseModel):
    primary_recommendation: OptimizationRecommendation
    alternatives: List[OptimizationRecommendation]
    savings_potential_usd: float
    savings_potential_inr: float


# ============ Multi-Provider Comparison Schemas ============
class ComparisonItem(BaseModel):
    provider: str
    model: str
    input_cost_per_1m_tokens: float
    output_cost_per_1m_tokens: float
    total_cost_for_1m_tokens: float
    quality_rating: float  # 0 to 10
    speed: str  # "fast", "medium", "slow"


class ComparisonResponse(BaseModel):
    task: str
    input_tokens_estimate: int
    output_tokens_estimate: int
    comparisons: List[ComparisonItem]
    cheapest_option: ComparisonItem
    best_quality_option: ComparisonItem
    best_balanced_option: ComparisonItem


# ============ Dashboard Schemas ============
class DashboardSummaryResponse(BaseModel):
    current_month_spend_usd: float
    current_month_spend_inr: float
    budget_used_percent: float
    days_remaining: int
    projected_end_month_spend_usd: float
    trending: str  # "up", "down", "stable"
    alerts_count: int
    top_5_models: List[Dict[str, Any]]
    cost_by_provider: Dict[str, float]
