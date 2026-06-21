from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime

class DataUploadResponse(BaseModel):
    message: str
    records_loaded: int
    columns: List[str]

class ForecastRequest(BaseModel):
    forecast_periods: Optional[int] = 12
    include_categories: Optional[bool] = True
    include_states: Optional[bool] = True

class ForecastResponse(BaseModel):
    total_revenue_2025: float
    predicted_revenue_2026: float
    revenue_growth: float
    top_state: str
    top_category: str
    forecast_data: List[Dict]
    category_forecasts: Dict
    state_forecasts: Dict
    trends: List[Dict]
    risks: List[Dict]
    metrics: Dict

class MetricsResponse(BaseModel):
    total_revenue: float
    total_orders: int
    avg_order_value: float
    unique_customers: int
    avg_rating: float
    delivery_success_rate: float
    top_state: str
    top_category: str
    repeat_customer_rate: float

class TrendAnalysisResponse(BaseModel):
    trends: List[Dict]
    risks: List[Dict]
    recommendations: List[str]