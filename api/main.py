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

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://retailiq:retailiq123@localhost:5432/retailiq")
engine = create_engine(DATABASE_URL)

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
    sql_used: str = ""
    data: str = ""

class InventoryItem(BaseModel):
    product_name: str
    category: str
    sku: str
    quantity: int
    unit_price: float
    reorder_level: int = 10
    supplier: str = ""

class InventoryUpdate(BaseModel):
    quantity: int

def classify(question: str) -> str:
    prompt = f"""Classify into one word only: sql, policy, or insight
Question: {question}
Answer:"""
    return llm.invoke(prompt).content.strip().lower().split()[0]

def run_sql(question: str):
    prompt = f"""Write a PostgreSQL query only. No markdown. No explanation.

Available tables:

1. fct_orders: order_id, customer_id, customer_city, customer_state,
   order_status, ordered_at, delivered_at, revenue, freight, total_revenue, item_count

2. products: product_id, product_category_name, product_weight_g, product_length_cm

3. order_items: order_id, product_id, seller_id, price, freight_value

For product category questions, JOIN order_items with products like this:
SELECT p.product_category_name, SUM(oi.price) as revenue
FROM order_items oi JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_category_name ORDER BY revenue DESC LIMIT 10

Limit all queries to 10 rows maximum.
Question: {question}"""

    sql = llm.invoke(prompt).content.strip()
    sql = sql.replace('```sql', '').replace('```', '').strip()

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

@app.get("/")
def root():
    return {"name": "RetailIQ API", "version": "1.0.0", "status": "running"}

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
    sql_used = ""
    data = ""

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

@app.get("/inventory")
def get_inventory():
    with engine.connect() as conn:
        df = pd.read_sql(text("""
            SELECT *,
            CASE
                WHEN quantity = 0 THEN 'out_of_stock'
                WHEN quantity <= reorder_level THEN 'low_stock'
                ELSE 'in_stock'
            END as stock_status
            FROM inventory
            ORDER BY category, product_name
        """), conn)
    return df.to_dict(orient='records')

@app.post("/inventory")
def add_inventory(item: InventoryItem):
    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO inventory
            (product_name, category, sku, quantity, unit_price, reorder_level, supplier)
            VALUES (:product_name, :category, :sku, :quantity, :unit_price, :reorder_level, :supplier)
        """), item.model_dump())
        conn.commit()
    return {"message": f"Product '{item.product_name}' added successfully"}

@app.put("/inventory/{sku}")
def update_stock(sku: str, update: InventoryUpdate):
    with engine.connect() as conn:
        conn.execute(text("""
            UPDATE inventory
            SET quantity = :quantity, last_updated = CURRENT_TIMESTAMP
            WHERE sku = :sku
        """), {"quantity": update.quantity, "sku": sku})
        conn.commit()
    return {"message": f"Stock updated for SKU {sku}"}

@app.delete("/inventory/{sku}")
def delete_inventory(sku: str):
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM inventory WHERE sku = :sku"), {"sku": sku})
        conn.commit()
    return {"message": f"Product {sku} deleted"}

@app.get("/inventory/stats/summary")
def inventory_summary():
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT
                COUNT(*) as total_products,
                SUM(quantity) as total_units,
                ROUND(SUM(quantity * unit_price)::numeric, 2) as total_value,
                COUNT(CASE WHEN quantity = 0 THEN 1 END) as out_of_stock,
                COUNT(CASE WHEN quantity <= reorder_level AND quantity > 0 THEN 1 END) as low_stock,
                COUNT(CASE WHEN quantity > reorder_level THEN 1 END) as in_stock
            FROM inventory
        """))
        row = result.fetchone()
    return {
        "total_products": row[0],
        "total_units": row[1],
        "total_value": float(row[2]),
        "out_of_stock": row[3],
        "low_stock": row[4],
        "in_stock": row[5]
    }