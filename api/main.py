from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from sqlalchemy import create_engine
from sqlalchemy.pool import NullPool
engine = create_engine("sqlite:///sales.db", poolclass=NullPool)
from pydantic import BaseModel
import psycopg2
import pandas as pd
DF = pd.read_sql("SELECT date, product, quantity, price, Country FROM sales", engine)
DF["revenue"] = DF["quantity"] * DF["price"]
DF["date"] = pd.to_datetime(DF["date"])
print("Data load ho gaya:", len(DF))

import io
app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

def get_db():
    return psycopg2.connect(host="localhost", dbname="sales_scope", user="postgres", password="postgres123")

class LoginData(BaseModel):
    email: str
    password: str

@app.get("/")
def home():
    return {"message": "SalesScope API chal rahi hai"}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/login")
def login(data: LoginData):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT email, role FROM users WHERE email=%s AND password_hash=%s", (data.email, data.password))
    user = cur.fetchone()
    cur.close()
    conn.close()
    if user:
        return {"message": "Login ho gaya", "email": user[0], "role": user[1]}
    else:
        return {"message": "Galat email ya password"}


@app.post("/api/uploads/preview")
async def preview(file: UploadFile = File(...)):
    content = await file.read()
    try:
        if file.filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        elif file.filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(400, "Sirf CSV ya Excel chalega")
    except Exception as e:
        raise HTTPException(400, f"File padh nahi paya: {e}")

    return {
        "filename": file.filename,
        "columns": list(df.columns),
        "total_rows": len(df),
        "preview": df.head(10).fillna("").to_dict(orient="records")
    }

@app.post("/api/uploads/mapping")
async def mapping(file: UploadFile = File(...), date_col: str = Form(...), product_col: str = Form(...), quantity_col: str = Form(...), price_col: str = Form(...)):
    content = await file.read()
    if file.filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(content))
    else:
        df = pd.read_excel(io.BytesIO(content))

    df = df.rename(columns={date_col: "date", product_col: "product", quantity_col: "quantity", price_col: "price"})
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    rejected = df["date"].isna() | df["quantity"].isna() | (df["quantity"] <= 0) | df["price"].isna()
    clean = df[~rejected]

    return {
        "clean_rows": len(clean),
        "rejected_rows": int(rejected.sum()),
        "preview": clean.head(10).to_dict(orient="records")
    }

@app.post("/api/uploads/store")
async def store(file: UploadFile = File(...), date_col: str = Form(...), product_col: str = Form(...), quantity_col: str = Form(...), price_col: str = Form(...)):
    content = await file.read()
    if file.filename.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(content))
    else:
        df = pd.read_excel(io.BytesIO(content))

    df = df.rename(columns={date_col: "date", product_col: "product", quantity_col: "quantity", price_col: "price"})
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    rejected = df["date"].isna() | df["quantity"].isna() | (df["quantity"] <= 0) | df["price"].isna()
    clean = df[~rejected]

    clean.to_sql("sales", engine, if_exists="append", index=False)

    return {
        "stored_rows": len(clean),
        "rejected_rows": int(rejected.sum()),
        "table": "sales"
    }

@app.get("/api/summary")
def summary(category: str = "All", region: str = "All", from_date: str = "", to_date: str = ""):
    df = DF.copy()
    if region.lower() != "all":
        df = df[df["Country"] == region]
    df["category"] = pd.cut(df["price"], bins=[0, 1, 5, 1000000], labels=["Low", "Medium", "High"])
    if category.lower() != "all":
        df = df[df["category"] == category]
    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=True)
    if from_date:
        df = df[df["date"] >= pd.to_datetime(from_date, errors="coerce")]
    if to_date:
        df = df[df["date"] < pd.to_datetime(to_date, errors="coerce") + pd.Timedelta(days=1)]
    df["revenue"] = df["quantity"] * df["price"]
    top = df.groupby("product")["revenue"].sum()
    top = top.sort_values(ascending=False).head(10)
    return {
        "total_rows": len(df),
        "total_revenue": float(df["revenue"].sum()),
        "total_quantity": float(df["quantity"].sum()),
        "top_products": top.to_dict()
    }
@app.get("/api/monthly-trend")
def monthly_trend(region: str = None, category: str = "All", from_date: str = None, to_date: str = None):
    df = DF.copy()
    df["date"] = pd.to_datetime(df["date"])
    if from_date:
        df = df[df["date"] >= pd.to_datetime(from_date, errors="coerce")]
    if to_date:
        df = df[df["date"] < pd.to_datetime(to_date, errors="coerce") + pd.Timedelta(days=1)]
    if region:
        col = "Country" if "Country" in df.columns else "country"
        df = df[df[col] == region] 
    df["category"] = pd.cut(df["price"], bins=[0, 1, 5, 1000000], labels=["Low", "Medium", "High"])
    if category != "All":
        df = df[df["category"] == category]  
    df["revenue"] = df["quantity"] * df["price"]
    monthly = df.groupby(df["date"].dt.to_period("M"))["revenue"].sum()
    return {"monthly_revenue": {str(k): float(v) for k, v in monthly.items()}}

@app.get("/api/region")
def region(category: str = "All"):
    df = DF.copy()
    if category != "All":
        df["category"] = pd.cut(df["price"], bins=[0, 1, 5, 1000000], labels=["Low", "Medium", "High"])
        df = df[df["category"] == category]
    col = "Country" if "Country" in df.columns else "country"
    df["revenue"] = df["quantity"] * df["price"]
    g = df.groupby(col)["revenue"].sum().sort_values(ascending=False).head(10)
    return {"labels": g.index.tolist(), "values": g.values.tolist()}

@app.get("/api/category")
def category():
    df  = DF.copy()
    df["revenue"] = df["quantity"] * df["price"]
    df["category"] = pd.cut(df["price"], bins=[0, 1, 5, 1000000], labels=["Low", "Medium", "High"])
    g = df.groupby("category", observed=True)["revenue"].sum()
    return {"labels": g.index.tolist(), "values": g.values.tolist()}

@app.get("/api/forecast")
def get_forecast(category: str = "All"):
    from sklearn.linear_model import LinearRegression
    df = DF.copy()
    if category.lower() != "all":
        df["category"] = pd.cut(df["price"], bins=[0, 1, 5, 1000000], labels=["Low", "Medium", "High"])
        df = df[df["category"] == category]
    df["date"] = pd.to_datetime(df["date"])
    df["revenue"] = df["quantity"] * df["price"]
    monthly = df.groupby(df["date"].dt.to_period("M"))["revenue"].sum()
    values = monthly.values
    x = [[i] for i in range(len(values))]
    train_x, train_y = x[:-3], values[:-3]
    test_x, test_y = x[-3:], values[-3:]
    model = LinearRegression()
    model.fit(train_x, train_y)
    pred = model.predict(test_x)
    mape = sum(abs(a - p) / a for a, p in zip(test_y, pred)) / len(test_y) * 100
    next_month_value = float(model.predict([[len(values)]])[0])
    last_vals = values[-12:]
    start = len(last_vals) - 3
    chart_data = []
    for i, (m, a) in enumerate(zip(monthly.index[-12:], last_vals)):
         p = float(pred[i - start]) if i >= start else None
         chart_data.append({"month": str(m), "actual": float(a), "predicted": p})
    return {"next_month_forecast": next_month_value, "mape": float(mape), "best_model": "Linear Regression", "chart_data": chart_data}

@app.get("/api/exports/clean.csv")
def download_clean_csv():
    from fastapi.responses import StreamingResponse
    output = io.StringIO()
    DF.to_csv(output, index=False)
    output.seek(0)
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=clean_sales.csv"})

@app.get("/api/exports/summary.pdf")
def download_summary_pdf():
    from fastapi.responses import StreamingResponse
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, 800, "SalesScope Summary Report")
    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 760, f"Total Revenue: {DF['revenue'].sum():,.0f}")
    pdf.drawString(50, 730, f"Total Orders (Rows): {len(DF)}")
    pdf.save()
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=summary.pdf"})