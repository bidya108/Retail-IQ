import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from sqlalchemy import create_engine, text
import pandas as pd

load_dotenv()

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

def classify_question(question: str) -> str:
    prompt = f"""Classify this retail question into exactly one category.
Question: {question}
Categories:
- sql: questions about sales, revenue, orders, customers, delivery numbers
- policy: questions about return, shipping, loyalty, fraud, seller rules
- insight: questions asking for analysis, recommendations or business advice

Reply with just one word: sql, policy, or insight"""
    return llm.invoke(prompt).content.strip().lower()

def query_sql(question: str) -> str:
    prompt = f"""Write a PostgreSQL query for this question.
Table: fct_orders
Columns: order_id, customer_id, customer_city, customer_state,
         order_status, ordered_at, delivered_at, revenue,
         freight, total_revenue, item_count

Question: {question}
Return ONLY the SQL query. No explanation. No markdown. No backticks. Limit 10 rows."""
    
    sql = llm.invoke(prompt).content.strip()
    sql = sql.replace('```sql','').replace('```','').strip()
    print(f"  [SQL] {sql}")
    
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(sql), conn)
        return df.to_string(index=False)
    except Exception as e:
        return f"Query error: {e}"

def query_policy(question: str) -> str:
    for key, policy in POLICIES.items():
        if key in question.lower():
            return policy
    return "Please ask about: return, shipping, loyalty, fraud, or seller policies."

def generate_insight(question: str, data: str) -> str:
    prompt = f"""You are RetailIQ, a retail analytics assistant.
Answer this question using the data provided. Be specific, cite numbers, be concise.

Question: {question}
Data: {data}

Answer:"""
    return llm.invoke(prompt).content.strip()

def chat(question: str) -> str:
    print(f"\nQ: {question}")
    print("-" * 50)
    
    category = classify_question(question)
    print(f"  [Category: {category}]")
    
    if category == "sql":
        data = query_sql(question)
        answer = generate_insight(question, data)
    elif category == "policy":
        data = query_policy(question)
        answer = data
    else:
        sql_data = query_sql(question)
        answer = generate_insight(question, sql_data)
    
    print(f"A: {answer}")
    return answer

if __name__ == "__main__":
    print("="*50)
    print("RetailIQ AI Copilot")
    print("="*50)
    
    questions = [
        "What are our top 5 states by revenue?",
        "Which product category makes the most money?",
        "What is our return policy for electronics?",
        "How many orders were cancelled?",
        "What is our shipping policy?"
    ]
    
    for q in questions:
        chat(q)
        print()
