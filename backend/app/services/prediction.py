"""
Prediction and Forecasting Engine
Predicts future spending based on historical data
"""

from typing import List, Dict, Tuple
from datetime import datetime, timedelta
import statistics


class PredictionEngine:
    """
    Time-series forecasting engine for cost prediction
    Uses simple statistical methods (can be extended with Prophet, ARIMA, etc.)
    """
    
    @staticmethod
    def simple_linear_trend(
        historical_data: List[float],
        forecast_periods: int = 30
    ) -> Tuple[List[float], float]:
        """
        Simple linear regression-based forecast
        
        Args:
            historical_data: List of past cost values
            forecast_periods: Number of periods to forecast
        
        Returns:
            (forecast_values, confidence_score)
        """
        if len(historical_data) < 2:
            return [], 0.0
        
        n = len(historical_data)
        x_mean = (n - 1) / 2
        y_mean = statistics.mean(historical_data)
        
        # Calculate slope (trend)
        numerator = sum((i - x_mean) * (historical_data[i] - y_mean) for i in range(n))
        denominator = sum((i - x_mean) ** 2 for i in range(n))
        
        if denominator == 0:
            slope = 0
        else:
            slope = numerator / denominator
        
        intercept = y_mean - slope * x_mean
        
        # Generate forecast
        forecast = []
        for i in range(n, n + forecast_periods):
            predicted_value = slope * i + intercept
            forecast.append(max(0, predicted_value))  # Don't predict negative costs
        
        # Calculate confidence (R-squared)
        ss_res = sum((historical_data[i] - (slope * i + intercept)) ** 2 for i in range(n))
        ss_tot = sum((y - y_mean) ** 2 for y in historical_data)
        confidence = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.5
        confidence = min(max(confidence, 0), 1)  # Clamp between 0 and 1
        
        return forecast, confidence
    
    @staticmethod
    def moving_average_forecast(
        historical_data: List[float],
        window_size: int = 7,
        forecast_periods: int = 30
    ) -> Tuple[List[float], float]:
        """
        Moving average-based forecast
        
        Args:
            historical_data: List of past cost values
            window_size: Size of moving average window
            forecast_periods: Number of periods to forecast
        
        Returns:
            (forecast_values, confidence_score)
        """
        if len(historical_data) < window_size:
            return [], 0.0
        
        # Calculate moving averages
        moving_avgs = []
        for i in range(len(historical_data) - window_size + 1):
            window = historical_data[i:i + window_size]
            moving_avgs.append(statistics.mean(window))
        
        # Trust the last moving average for forecast
        last_avg = moving_avgs[-1]
        forecast = [last_avg] * forecast_periods
        
        # Confidence based on volatility (lower volatility = higher confidence)
        volatility = statistics.stdev(moving_avgs) if len(moving_avgs) > 1 else 0
        mean_avg = statistics.mean(moving_avgs)
        cv = (volatility / mean_avg) if mean_avg > 0 else 0
        confidence = 1 / (1 + cv)  # Inverse relationship with coefficient of variation
        
        return forecast, confidence
    
    @staticmethod
    def exponential_smoothing(
        historical_data: List[float],
        alpha: float = 0.3,
        forecast_periods: int = 30
    ) -> Tuple[List[float], float]:
        """
        Exponential smoothing forecast (simple version)
        
        Args:
            historical_data: List of past cost values
            alpha: Smoothing factor (0.1-0.3 for stronger smoothing, 0.3-0.5 for lighter)
            forecast_periods: Number of periods to forecast
        
        Returns:
            (forecast_values, confidence_score)
        """
        if len(historical_data) < 2:
            return [], 0.0
        
        # Initialize level with first value
        level = historical_data[0]
        
        # Apply exponential smoothing
        smoothed = [level]
        for value in historical_data[1:]:
            level = alpha * value + (1 - alpha) * level
            smoothed.append(level)
        
        # Forecast: use last smoothed level
        last_level = smoothed[-1]
        forecast = [last_level] * forecast_periods
        
        # Confidence based on recent stability
        recent_values = historical_data[-5:] if len(historical_data) >= 5 else historical_data
        recent_volatility = statistics.stdev(recent_values) if len(recent_values) > 1 else 0
        mean_recent = statistics.mean(recent_values)
        cv = (recent_volatility / mean_recent) if mean_recent > 0 else 0
        confidence = 1 / (1 + cv * 2)  # Adjust confidence based on volatility
        
        return forecast, confidence
    
    @staticmethod
    def ensemble_forecast(
        historical_data: List[float],
        forecast_periods: int = 30
    ) -> Tuple[List[float], float, Dict[str, float]]:
        """
        Ensemble of multiple forecasting methods
        
        Args:
            historical_data: List of past cost values
            forecast_periods: Number of periods to forecast
        
        Returns:
            (forecast_values, confidence_score, method_scores)
        """
        forecasts = {}
        confidences = {}
        
        # Linear trend
        linear_forecast, linear_conf = PredictionEngine.simple_linear_trend(
            historical_data, forecast_periods
        )
        if linear_forecast:
            forecasts['linear'] = linear_forecast
            confidences['linear'] = linear_conf
        
        # Moving average
        ma_forecast, ma_conf = PredictionEngine.moving_average_forecast(
            historical_data, forecast_periods=forecast_periods
        )
        if ma_forecast:
            forecasts['moving_average'] = ma_forecast
            confidences['moving_average'] = ma_conf
        
        # Exponential smoothing
        exp_forecast, exp_conf = PredictionEngine.exponential_smoothing(
            historical_data, forecast_periods=forecast_periods
        )
        if exp_forecast:
            forecasts['exponential'] = exp_forecast
            confidences['exponential'] = exp_conf
        
        # Ensemble forecast (average of all methods)
        if forecasts:
            ensemble = []
            for i in range(forecast_periods):
                values = [f[i] for f in forecasts.values() if i < len(f)]
                ensemble.append(statistics.mean(values) if values else 0)
            
            # Average confidence
            avg_confidence = statistics.mean(confidences.values())
        else:
            ensemble = [0] * forecast_periods
            avg_confidence = 0.0
        
        return ensemble, avg_confidence, confidences
    
    @staticmethod
    def detect_anomaly(
        historical_data: List[float],
        current_value: float,
        sensitivity: float = 2.0
    ) -> Tuple[bool, float]:
        """
        Detect anomalies in spending
        
        Args:
            historical_data: List of past cost values
            current_value: Current value to check
            sensitivity: Standard deviations threshold (default: 2 = 95% confidence)
        
        Returns:
            (is_anomaly, z_score)
        """
        if len(historical_data) < 2:
            return False, 0.0
        
        mean = statistics.mean(historical_data)
        stdev = statistics.stdev(historical_data)
        
        if stdev == 0:
            return current_value != mean, float('inf') if current_value != mean else 0.0
        
        z_score = (current_value - mean) / stdev
        is_anomaly = abs(z_score) > sensitivity
        
        return is_anomaly, z_score
    
    @staticmethod
    def calculate_trend(
        historical_data: List[float]
    ) -> Tuple[str, float]:
        """
        Analyze spending trend
        
        Args:
            historical_data: List of past cost values
        
        Returns:
            (trend_direction, trend_percentage)
            trend_direction: "increasing", "decreasing", or "stable"
        """
        if len(historical_data) < 2:
            return "stable", 0.0
        
        first_half_avg = statistics.mean(historical_data[:len(historical_data)//2])
        second_half_avg = statistics.mean(historical_data[len(historical_data)//2:])
        
        if first_half_avg == 0:
            trend_percentage = 0.0
        else:
            trend_percentage = ((second_half_avg - first_half_avg) / first_half_avg) * 100
        
        # Determine trend direction (with 5% dead zone to avoid noise)
        if trend_percentage > 5:
            trend_direction = "increasing"
        elif trend_percentage < -5:
            trend_direction = "decreasing"
        else:
            trend_direction = "stable"
        
        return trend_direction, trend_percentage


# Initialize global prediction engine
prediction_engine = PredictionEngine()
