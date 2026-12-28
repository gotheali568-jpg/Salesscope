# SalesScope

Sales dashboard and forecasting project. Upload sales data, see KPIs and charts, and get next month sales forecast.

## Live Demo
- Dashboard: https://salesscope-neqn.onrender.com
- API: https://salesscope-api.onrender.com
- API Docs: https://salesscope-api.onrender.com/docs

## Features
- KPI cards: Total Revenue, Total Orders, Total Quantity, Average Order Value
- Charts: Monthly Revenue Trend, Top Products, Category Share, Region Comparison
- Filters: Date range, Category, Region
- Forecast: Next month revenue using Moving Average and Linear Regression, with MAPE error
- API built with FastAPI, Dashboard built with React

## Tech Stack
- Backend: Python, FastAPI, pandas, SQLAlchemy, SQLite
- Frontend: React, Vite, Recharts
- Forecast: scikit-learn Linear Regression, Moving Average

## How to Run Locally
Backend:
cd api
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

Frontend:
npm install
npm run dev

## API Endpoints
- GET /api/summary : KPI values
- GET /api/monthly-trend : Monthly revenue data
- GET /api/forecast : Next month forecast and MAPE
- GET /health : Health check

## Forecast Result
- Next Month Forecast: 777933.68
- Best Model: Linear Regression
- MAPE: 52.21%

## Model Card
- Data: UCI Online Retail sales data, 513135 rows
- Models tried: Moving Average, Linear Regression
- Best model: Linear Regression
- Limit: MAPE zyada hai kyunki data purana hai aur monthly sales me bahut upar neeche hota hai. Ye forecast sirf idea ke liye hai, final business decision ke liye nahi.

## Insights
- Total Revenue: 10169713.57 (Rs 1.01 Crore)
- Total Orders: 513135
- Average Order Value: Rs 20, matlab chhote orders zyada hain
- Monthly sales me upar neeche bahut hai, isliye forecast error bhi zyada hai
- Top Products chart me Manual sabse upar dikh raha hai

## Note
Render free tier pe API so jati hai, isliye pehli baar kholne pe 40 to 50 seconds lag sakte hain.
