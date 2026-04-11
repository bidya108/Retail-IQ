import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from sqlalchemy import create_engine, text
import pandas as pd
import json

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

engine = create_engine('postgresql://retailiq:retailiq123@localhost:5432/retailiq')

def analyze_product_description(description):
    print(f"\nAnalyzing product: {description}")
    
    prompt = f"""
You are a retail product analyst. Analyze this product description and return JSON:
{{
    "product_type": "type of product",
    "estimated_price_range": "price range in USD",
    "condition": "new/used/damaged",
    "category": "electronics/clothing/furniture/sports/beauty/other",
    "quality_score": "1-10",
    "recommendation": "should we stock this product yes/no and why"
}}

Product: {description}
Return ONLY valid JSON, nothing else.
"""
    response = llm.invoke(prompt).content.strip()
    response = response.replace('```json','').replace('```','').strip()
    try:
        return json.loads(response)
    except:
        return {"raw_response": response}

def cross_reference_with_sql():
    query = text("""
        SELECT 
            p.product_category_name,
            COUNT(oi.order_id) as total_orders,
            ROUND(AVG(oi.price)::numeric, 2) as avg_price,
            ROUND(SUM(oi.price)::numeric, 2) as total_revenue
        FROM products p
        JOIN order_items oi ON p.product_id = oi.product_id
        GROUP BY p.product_category_name
        ORDER BY total_orders DESC
        LIMIT 10
    """)
    with engine.connect() as conn:
        return pd.read_sql(query, conn)

def generate_insight(analysis, sql_data):
    prompt = f"""
You are a retail analyst. Given this product analysis and top category sales data,
provide 3 specific business insights with data references.

Product Analysis: {json.dumps(analysis, indent=2)}

Top Categories by Sales:
{sql_data.to_string(index=False)}
"""
    return llm.invoke(prompt).content

if __name__ == "__main__":
    print("="*50)
    print("RetailIQ Multimodal Product Analyzer")
    print("="*50)

    # Test products
    products = [
        "A silver smartwatch with a cracked screen, leather strap, shows Apple logo",
        "Brand new red sports running shoes, Nike, size 42, original box included",
        "Wooden dining table, 6 seater, light oak finish, minor scratches on surface"
    ]

    sql_data = cross_reference_with_sql()

    for product in products:
        print(f"\n{'='*40}")
        analysis = analyze_product_description(product)
        print("Analysis:")
        for k, v in analysis.items():
            print(f"  {k}: {v}")
        
        print("\nGenerating insights...")
        insights = generate_insight(analysis, sql_data)
        print(f"Insights:\n{insights}")
        print()

    print("\nTop Categories in Database:")
    print(sql_data)
