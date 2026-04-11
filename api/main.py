from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from sqlalchemy import create_engine, text
import pandas as pd

load_dotenv()

app = FastAPI(
    title="RetailIQ API",
    description="AI-powered retail analytics platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

engine = create_engine('postgresql://retailiq:retailiq123@localhost:5432/retailiq')

POLICIES = {
    "return": "Electronics: 15-day return. General: 30-day return in original condition. Food: no returns.",
    "shipping": "Standard: 5-8 days. Express (SP/RJ/MG): 2-3 days. Free shipping above R$150.",
    "loyalty": "Bronze: 0-2 orders/year. Silver: 3-5. Gold: 6-10 (10% discount). Platinum: 11+ (free express).",
    "fraud": "Suspicious orders held for review. Chargebacks >2% = suspension.",
    "seller": "Min 4.0 star rating required. Late delivery >7 days incurs penalty."
}

class Question(BaseModel):
    question: str

class Answer(BaseModel):
    question: str
    answer: str
    category: str
    sql_used: str = None
    data: str = None

def classify(question: str) -> str:
    prompt = f"""Classify into one word only: sql, policy, or insight
Question: {question}
Answer:"""
    return llm.invoke(prompt).content.strip().lower().split()[0]

def run_sql(question: str):
    prompt = f"""Write PostgreSQL query only. No markdown. No explanation.
Table: fct_orders
Columns: order_id, customer_id, customer_city, customer_state,
         order_status, ordered_at, delivered_at, revenue,
         freight, total_revenue, item_count
Limit 10 rows.
Question: {question}"""
    
    sql = llm.invoke(prompt).content.strip()
    sql = sql.replace('```sql','').replace('```','').strip()
    
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(sql), conn)
        return sql, df.to_string(index=False)
    except Exception as e:
        return sql, f"Error: {e}"

def get_policy(question: str) -> str:
    for key, policy in POLICIES.items():
        if key in question.lower():
            return policy
    return "Ask about: return, shipping, loyalty, fraud, or seller policies."

def get_answer(question: str, data: str) -> str:
    prompt = f"""You are RetailIQ AI. Answer concisely using the data. Cite numbers.
Question: {question}
Data: {data}
Answer:"""
    return llm.invoke(prompt).content.strip()

# ── Routes ──

@app.get("/")
def root():
    return {
        "name": "RetailIQ API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": ["/ask", "/stats", "/health"]
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/stats")
def stats():
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT 
                COUNT(*) as total_orders,
                ROUND(SUM(total_revenue)::numeric, 2) as total_revenue,
                ROUND(AVG(total_revenue)::numeric, 2) as avg_order_value,
                COUNT(DISTINCT customer_state) as states_covered
            FROM fct_orders
        """))
        row = result.fetchone()
    return {
        "total_orders": row[0],
        "total_revenue": float(row[1]),
        "avg_order_value": float(row[2]),
        "states_covered": row[3]
    }

@app.post("/ask", response_model=Answer)
def ask(body: Question):
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    category = classify(question)
    sql_used: str = ""
    data = None
    
    if category == "policy":
        data = get_policy(question)
        answer = data
    else:
        sql_used, data = run_sql(question)
        answer = get_answer(question, data)
    
    return Answer(
        question=question,
        answer=answer,
        category=category,
        sql_used=sql_used,
        data=data
    )