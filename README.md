# Sales Analytics & 2026 Forecasting Dashboard

A lightweight sales analytics and forecasting application that analyzes 2025 sales data and predicts 2026 trends using FastAPI, Prophet, and interactive visualizations.

## 🚀 Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd sales-forecast-dashboard

# Setup virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt

# Start server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Open browser
# http://localhost:8000
```

## 📊 Features

### Analytics
- **KPI Dashboard** - Revenue, growth, top states/categories
- **Sales Trends** - Historical vs forecast comparison
- **State Analysis** - Top & underperforming states
- **Category Analysis** - Revenue distribution by category
- **Customer Insights** - Repeat customers, revenue contribution

### Forecasting (2026)
- **Prophet Model** - Primary with seasonality handling
- **Random Forest** - Non-linear revenue prediction
- **Monthly, Category & State** forecasts
- **Model Evaluation** - MAE, RMSE, R², MAPE

### Risk & Trends
- **Risk Detection** - Declining states/categories, concentration risk, high returns
- **Trend Detection** - Emerging categories, fast-growing states, seasonal peaks
- **Actionable Recommendations** - Data-driven insights

### Interactive Dashboard
- Responsive design with 4 interactive charts (Plotly)
- KPI cards with real-time metrics
- Risk analysis panel with severity levels
- Export forecast data as JSON

## 🛠️ Tech Stack

| Backend | Frontend |
|---------|----------|
| Python 3.9+ | HTML5 |
| FastAPI | CSS3 |
| Pandas/NumPy | Vanilla JS |
| Scikit-learn | Plotly.js |
| Prophet | |
| Statsmodels | |

## 📁 Project Structure

```
sales-forecast-dashboard/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── data_processor.py    # Data cleaning
│   ├── forecasting_engine.py # Forecast models
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/dashboard.js
├── data/
│   └── sales_data_2025.csv
├── launch.bat               # Windows start
└── launch.sh                # Linux/Mac start
```

## 📊 Required Data Format

Place `sales_data_2025.csv` in the `data/` folder with these columns:

| Column | Required |
|--------|----------|
| OrderID | Yes |
| Date | Yes |
| Customer_ID | Yes |
| Product_Category | Yes |
| Quantity | Yes |
| Unit Price | Yes |
| Total Sales | Yes |
| State | Yes |
| Delivery Status | No |
| Review Rating | No |

> **Note:** Column name variations are auto-detected (e.g., `Total_Sales_INR` → `Total Sales`)

## 🚨 Troubleshooting

| Issue | Solution |
|-------|----------|
| Charts not loading | Access via `http://localhost:8000` (not `file://`) |
| Data not loading | Ensure CSV is in `data/` folder |
| Port in use | Change port: `--port 8080` |
| CORS errors | Always use `http://localhost:8000` |

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Dashboard |
| `/api/upload` | POST | Upload CSV |
| `/api/metrics` | GET | KPI metrics |
| `/api/forecast` | POST | Generate forecast |
| `/api/trends` | GET | Risks & opportunities |
| `/api/export/forecast` | GET | Export data |
| `/api/health` | GET | Health check |

## 📝 License

MIT License

---

**Made with ❤️**