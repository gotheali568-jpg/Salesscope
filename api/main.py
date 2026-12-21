from fastapi import FastAPI, UploadFile, File, HTTPException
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