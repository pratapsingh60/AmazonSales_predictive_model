from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import pandas as pd
import numpy as np
import json
import os
from pathlib import Path
from datetime import datetime
import uvicorn
import sys
import traceback

# Add backend directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_processor import DataProcessor
from forecasting_engine import ForecastingEngine
from models import *

# Create FastAPI app
app = FastAPI(title="Sales Analytics & Forecasting Dashboard")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
data_processor = None
forecasting_engine = None
forecast_results = None
data_loaded = False

# Get the base directory
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = BASE_DIR / "data"

# Create directories
FRONTEND_DIR.mkdir(exist_ok=True)
(FRONTEND_DIR / "css").mkdir(exist_ok=True)
(FRONTEND_DIR / "js").mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# Mount static files
app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")

def find_csv_file():
    """Find CSV file in data directory"""
    csv_files = list(DATA_DIR.glob("*.csv"))
    if not csv_files:
        csv_files = list(Path(".").glob("*.csv"))
    if not csv_files:
        csv_files = list(Path(__file__).parent.glob("*.csv"))
    return csv_files[0] if csv_files else None

def load_data_automatically():
    """Automatically load data from CSV file"""
    global data_processor, forecasting_engine, data_loaded
    
    if data_loaded:
        return True
    
    try:
        csv_file = find_csv_file()
        
        if not csv_file:
            print("=" * 60)
            print("❌ No CSV file found")
            print(f"  - {DATA_DIR}/")
            print("=" * 60)
            return False
        
        print(f"✅ Found CSV file: {csv_file}")
        
        data_processor = DataProcessor(str(csv_file))
        data_processor.load_data()
        data_processor.clean_data()
        data_processor.feature_engineering()
        forecasting_engine = ForecastingEngine(data_processor)
        data_loaded = True
        
        print(f"✅ Data loaded: {len(data_processor.df)} records")
        return True
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        traceback.print_exc()
        return False

@app.on_event("startup")
async def startup_event():
    """Load data automatically when server starts"""
    print("=" * 60)
    print("🚀 Starting Sales Analytics Dashboard")
    print("=" * 60)
    load_data_automatically()
    print("=" * 60)

@app.get("/")
@app.get("/index.html")
async def root():
    """Serve the main dashboard page"""
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return HTMLResponse("<h1>Sales Analytics Dashboard</h1><p>Frontend files not found.</p>")

@app.post("/api/upload")
async def upload_data(file: UploadFile = File(...)):
    """Upload and process CSV file"""
    global data_processor, forecasting_engine, data_loaded
    
    try:
        file_path = DATA_DIR / file.filename
        content = await file.read()
        
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        
        data_processor = DataProcessor(str(file_path))
        data_processor.load_data()
        data_processor.clean_data()
        data_processor.feature_engineering()
        forecasting_engine = ForecastingEngine(data_processor)
        data_loaded = True
        
        return {
            "message": "Data uploaded successfully",
            "records_loaded": len(data_processor.df),
            "columns": data_processor.df.columns.tolist()
        }
    
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/load-status")
async def get_load_status():
    """Check if data is loaded"""
    return {
        "data_loaded": data_loaded,
        "records_loaded": len(data_processor.df) if data_processor else 0,
        "data_directory": str(DATA_DIR),
        "csv_files": [f.name for f in DATA_DIR.glob("*.csv")]
    }

@app.get("/api/debug-forecast")
async def debug_forecast():
    """Debug endpoint to check forecast data"""
    global forecast_results
    
    if forecast_results is None:
        return {"error": "No forecast generated yet"}
    
    results = forecast_results
    
    return {
        "has_forecast": True,
        "prophet_data_length": len(results.get('prophet_forecast', [])),
        "prophet_sample": results.get('prophet_forecast', [])[:5],
        "total_forecast": results.get('total_forecast_2026', 0),
        "categories": len(results.get('category_forecasts', {})),
        "states": len(results.get('state_forecasts', {})),
        "trends": len(results.get('trends', [])),
        "risks": len(results.get('risks', [])),
        "full_results_keys": list(results.keys())
    }

@app.get("/api/metrics")
async def get_metrics():
    """Get key business metrics"""
    if not data_loaded or data_processor is None:
        if not load_data_automatically():
            raise HTTPException(status_code=400, detail="No data loaded")
    
    try:
        metrics = data_processor.get_aggregated_metrics()
        return {
            "total_revenue": float(metrics['total_revenue']),
            "total_orders": int(metrics['total_orders']),
            "avg_order_value": float(metrics['avg_order_value']),
            "unique_customers": int(metrics['unique_customers']),
            "avg_rating": float(metrics['avg_rating']),
            "delivery_success_rate": float(metrics['delivery_success_rate']),
            "top_state": metrics['top_state'],
            "top_category": metrics['top_category'],
            "repeat_customer_rate": float(metrics['repeat_customer_rate'])
        }
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/forecast")
async def generate_forecast():
    """Generate forecasts for 2026"""
    global forecast_results, data_processor, forecasting_engine
    
    if not data_loaded or forecasting_engine is None:
        if not load_data_automatically():
            raise HTTPException(status_code=400, detail="No data loaded")
    
    try:
        print("\n" + "="*60)
        print("🚀 Generating Forecast...")
        print("="*60)
        
        # Generate all forecasts
        all_results = forecasting_engine.get_all_forecasts()
        
        # Store in global variable
        forecast_results = all_results
        
        print(f"📊 Forecast results stored:")
        print(f"   Prophet data: {len(forecast_results.get('prophet_forecast', []))} points")
        print(f"   Total forecast: ₹{forecast_results.get('total_forecast_2026', 0):,.2f}")
        print(f"   Categories: {len(forecast_results.get('category_forecasts', {}))}")
        print(f"   States: {len(forecast_results.get('state_forecasts', {}))}")
        
        # Calculate growth
        metrics = data_processor.get_aggregated_metrics()
        total_2025 = float(metrics['total_revenue'])
        total_2026 = float(forecast_results.get('total_forecast_2026', 0))
        growth = ((total_2026 - total_2025) / total_2025) * 100 if total_2025 > 0 else 0
        
        # Build 2025 historical monthly actuals for the trend chart
        historical_data = []
        try:
            ts = data_processor.prepare_time_series_data()
            if ts and ts.get('monthly') is not None:
                monthly_df = ts['monthly']
                hist_2025 = monthly_df[monthly_df['ds'].dt.year == 2025]
                historical_data = [
                    {'ds': str(row['ds'].date()), 'yhat': float(row['y'])}
                    for _, row in hist_2025.iterrows()
                ]
        except Exception as hist_err:
            print(f"⚠️ Could not build historical data: {hist_err}")

        # Prepare response
        response = {
            "total_revenue_2025": total_2025,
            "predicted_revenue_2026": total_2026,
            "revenue_growth": float(growth),
            "top_state": metrics['top_state'],
            "top_category": metrics['top_category'],
            "historical_data": historical_data,
            "forecast_data": forecast_results.get('prophet_forecast', []),
            "category_forecasts": forecast_results.get('category_forecasts', {}),
            "state_forecasts": forecast_results.get('state_forecasts', {}),
            "trends": forecast_results.get('trends', []),
            "risks": forecast_results.get('risks', []),
            "metrics": forecast_results.get('random_forest_metrics', {})
        }
        
        print(f"✅ Response prepared with {len(response['forecast_data'])} forecast points")
        print("="*60 + "\n")
        
        return response
        
    except Exception as e:
        print(f"❌ Error generating forecast: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/trends")
async def get_trends():
    """Get trend analysis and risk assessment"""
    global forecast_results
    
    if forecast_results is None:
        raise HTTPException(status_code=400, detail="Please run forecast first")
    
    try:
        trends = forecast_results.get('trends', [])
        risks = forecast_results.get('risks', [])
        
        recommendations = []
        
        for trend in trends:
            if trend.get('type') == 'Emerging Category':
                recommendations.append(
                    f"Increase inventory and marketing focus on {trend.get('category', '')} "
                    f"showing {trend.get('growth_rate', 0):.1f}% growth"
                )
            elif trend.get('type') == 'Fast-growing State':
                recommendations.append(
                    f"Expand operations in {trend.get('state', '')} with "
                    f"{trend.get('growth_rate', 0):.1f}% growth rate"
                )
        
        for risk in risks:
            if risk.get('type') == 'Declining State':
                recommendations.append(
                    f"Investigate underperformance in {risk.get('state', '')} "
                    f"with {risk.get('growth_rate', 0):.1f}% decline"
                )
            elif risk.get('type') == 'High Return Rate':
                recommendations.append(
                    f"Quality review needed for {risk.get('product', '')} "
                    f"with {risk.get('return_rate', 0):.1f}% return rate"
                )
        
        return {
            "trends": trends,
            "risks": risks,
            "recommendations": recommendations[:10]
        }
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/export/forecast")
async def export_forecast():
    """Export forecast data as JSON"""
    if forecast_results is None:
        raise HTTPException(status_code=400, detail="No forecast available")
    
    try:
        export_data = {
            'export_date': datetime.now().isoformat(),
            'forecast_results': forecast_results,
            'metadata': {
                'total_records': len(data_processor.df) if data_processor else 0,
                'forecast_period': '2026',
                'models_used': ['Prophet', 'Random Forest']
            }
        }
        
        return JSONResponse(content=export_data)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "data_loaded": data_loaded,
        "forecast_generated": forecast_results is not None,
        "records": len(data_processor.df) if data_processor else 0
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )