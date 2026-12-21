from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from sqlalchemy import create_engine
engine = create_engine("sqlite:///sales.db")
from pydantic import BaseModel
import psycopg2
import pandas as pd
import io
app = FastAPI()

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
def summary():
    df = pd.read_sql("SELECT * FROM sales", engine)
    df["revenue"] = df["quantity"] * df["price"]
    top = df.groupby("product")["revenue"].sum().sort_values(ascending=False).head(5)
    return {
        "total_rows": len(df),
        "total_revenue": float(df["revenue"].sum()),
        "total_quantity": float(df["quantity"].sum()),
        "top_products": top.to_dict()
    }

@app.get("/api/monthly-trend")
def monthly_trend():
    df = pd.read_sql("SELECT * FROM sales", engine)
    df["date"] = pd.to_datetime(df["date"])
    df["revenue"] = df["quantity"] * df["price"]
    monthly = df.groupby(df["date"].dt.to_period("M"))["revenue"].sum()
    return {"monthly_revenue": {str(k): float(v) for k, v in monthly.items()}}