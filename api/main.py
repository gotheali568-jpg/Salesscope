from fastapi import FastAPI
from pydantic import BaseModel
import psycopg2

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