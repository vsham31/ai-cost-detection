from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

Base = declarative_base()


class UserModel(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True)
    name = Column(String(255))
    organization = Column(String(255))
    api_key = Column(String(255), unique=True, index=True)
    monthly_budget = Column(Float, default=1000.0)  # in USD
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    cost_records = relationship("CostRecordModel", back_populates="user", cascade="all, delete-orphan")
    predictions = relationship("PredictionModel", back_populates="user", cascade="all, delete-orphan")
    budget_alerts = relationship("BudgetAlertModel", back_populates="user", cascade="all, delete-orphan")


class ProviderEnum(str, enum.Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    COHERE = "cohere"


class ModalityEnum(str, enum.Enum):
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"


class CostRecordModel(Base):
    __tablename__ = "cost_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    provider = Column(SQLEnum(ProviderEnum), index=True)
    model = Column(String(255), index=True)
    modality = Column(SQLEnum(ModalityEnum))
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    input_count = Column(Integer, default=0)  # for images
    cost_usd = Column(Float)
    cost_inr = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    metadata = Column(Text, nullable=True)  # JSON string for additional data
    
    # Relationships
    user = relationship("UserModel", back_populates="cost_records")


class PredictionModel(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    prediction_type = Column(String(50))  # "monthly_spend", "trend", etc.
    predicted_value = Column(Float)
    confidence_score = Column(Float)  # 0 to 1
    model_used = Column(String(255))  # "arima", "prophet", etc.
    period = Column(String(50))  # "30_days", "90_days", etc.
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    valid_until = Column(DateTime)
    
    # Relationships
    user = relationship("UserModel", back_populates="predictions")


class BudgetAlertModel(Base):
    __tablename__ = "budget_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    alert_type = Column(String(50))  # "spending_threshold", "anomaly", etc.
    threshold_percentage = Column(Float)  # 50, 80, 100, etc.
    is_triggered = Column(Boolean, default=False)
    triggered_at = Column(DateTime, nullable=True)
    message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("UserModel", back_populates="budget_alerts")


class OptimizationRecommendationModel(Base):
    __tablename__ = "optimization_recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    task_description = Column(Text)
    recommended_provider = Column(SQLEnum(ProviderEnum))
    recommended_model = Column(String(255))
    cost_per_1k_tokens = Column(Float)
    expected_savings_percent = Column(Float)
    quality_score = Column(Float)  # 0 to 10
    reasoning = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
