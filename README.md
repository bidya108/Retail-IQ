# RetailIQ — Smart Retail Intelligence Platform

An end-to-end AI-powered retail analytics platform built with SQL, RAG, multimodal AI, and machine learning. Designed to help retail managers make data-driven decisions through natural language queries, automated insights, and predictive analytics.

---

## Live Demo

Ask the AI anything about retail performance:
- "What are our top 5 states by revenue?"
- "Which product category makes the most money?"
- "What is our return policy for electronics?"
- "How many orders were cancelled?"

---

## What This Project Does

RetailIQ ingests 1.5 million rows of real Brazilian e-commerce data, transforms it into a SQL data warehouse, runs machine learning models on top, and serves everything through an AI copilot that answers business questions in plain English — pulling from both live SQL data and policy documents simultaneously.

---

## Architecture
Raw Data (9 CSV files, 1.5M rows)
↓
PostgreSQL + pgvector (SQL Warehouse)
↓
dbt (Star Schema — staging → marts)
↓
┌─────────────────────────────────┐
│         AI Intelligence         │
│  ┌──────────┐  ┌─────────────┐ │
│  │ RAG Engine│  │  ML Models  │ │
│  │ LangChain │  │  XGBoost    │ │
│  │ pgvector  │  │  MLflow     │ │
│  └──────────┘  └─────────────┘ │
│  ┌──────────────────────────┐  │
│  │   LangGraph AI Copilot   │  │
│  │   Routes SQL vs Policy   │  │
│  └──────────────────────────┘  │
│  ┌──────────────────────────┐  │
│  │  Multimodal Analyzer     │  │
│  │  Product Image + SQL     │  │
│  └──────────────────────────┘  │
└─────────────────────────────────┘
↓
FastAPI REST API
(/ask  /stats  /health)

---

## Key Features

### SQL Data Warehouse
- 9 tables, 1.5 million rows of real retail data
- Star schema built with dbt — staging, intermediate, and mart layers
- Fact table joining orders, customers, products, and payments
- Data quality checks with dbt tests

### Exploratory Data Analysis
- Sales by state — SP leads with R$5.9M revenue
- Monthly revenue trend across 2016–2018
- Delivery time distribution analysis
- RFM customer segmentation — 24,107 Champions identified

### Machine Learning
- XGBoost customer churn prediction model
- AUC-ROC score of 0.856
- Features: order frequency, freight ratio, delivery count
- All experiments tracked with MLflow

### RAG Engine
- Ingests retail policy documents and product catalogues
- Hybrid retrieval — semantic search + keyword matching
- Answers questions with citations from source documents
- Fuses document answers with live SQL data

### Multimodal Product Analyzer
- Accepts product descriptions and images as input
- Extracts structured product attributes using AI
- Cross-references extracted data against SQL inventory
- Generates business insights with data citations

### AI Retail Copilot
- Natural language interface for retail managers
- Automatically routes questions to SQL or policy documents
- Generates SQL queries from plain English
- Returns cited, data-backed answers

### REST API
- `GET /` — API info
- `GET /health` — health check
- `GET /stats` — live platform KPIs
- `POST /ask` — ask any retail question in plain English

---

## Tech Stack

| Layer | Technology |
|---|---|
| Database | PostgreSQL + pgvector |
| Data transformation | dbt |
| Machine learning | XGBoost, scikit-learn |
| Experiment tracking | MLflow |
| LLM | Groq — Llama 3.3 70B |
| Vision AI | Google Gemini Flash |
| RAG | LangChain + ChromaDB |
| Agent | LangGraph |
| Embeddings | sentence-transformers |
| API | FastAPI |
| Containerisation | Docker |
| Language | Python 3.11 |

---

## Dataset

**Olist Brazilian E-Commerce Dataset** (Kaggle)
- 99,441 orders
- 1.5 million total rows across 9 tables
- Real anonymised transaction data from 2016–2018
- Covers customers, orders, products, sellers, payments, reviews

---

## Results

| Metric | Value |
|---|---|
| Total orders | 99,441 |
| Total revenue | R$15,843,553 |
| Average order value | R$160.58 |
| States covered | 27 |
| Churn model AUC | 0.856 |
| Customers analysed | 99,441 |
| Champion customers | 24,107 |
| Peak revenue month | November 2017 — R$1.17M |

---

## Project Structure
retailiq/
├── data/           # Dataset loading scripts
├── dbt/            # dbt models — staging + marts
├── notebooks/      # EDA Jupyter notebooks + charts
├── ml/             # ML model training + MLflow
├── rag/            # RAG engine + document store
├── multimodal/     # Product image analyzer
├── agent/          # LangGraph AI copilot
├── api/            # FastAPI backend
└── tests/          # Unit tests

---

## Setup

```bash
# Clone the repo
git clone https://github.com/Sahildas2003/retailiq.git
cd retailiq

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start PostgreSQL
docker run -d --name retailiq-db \
  -e POSTGRES_USER=retailiq \
  -e POSTGRES_PASSWORD=retailiq123 \
  -e POSTGRES_DB=retailiq \
  -p 5432:5432 pgvector/pgvector:pg16

# Add your API keys to .env
cp .env.example .env

# Run the API
uvicorn api.main:app --reload --port 8000
```

---

## API Example

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What are our top 5 states by revenue?"}'
```

Response:
```json
{
  "question": "What are our top 5 states by revenue?",
  "answer": "The top 5 states by revenue are SP (R$5.9M), RJ (R$2.1M), MG (R$1.8M), RS (R$885K), PR (R$800K)",
  "category": "sql",
  "sql_used": "SELECT customer_state, SUM(total_revenue) FROM fct_orders GROUP BY customer_state ORDER BY 2 DESC LIMIT 5"
}
```

---

## Target Industry

This project is built for enterprise retail companies — Amazon, Tesco, Walmart, Flipkart, Myntra — and consulting firms delivering retail analytics projects for US and UK clients.

Skills demonstrated: SQL engineering, dbt, ML engineering, LLM integration, RAG, multimodal AI, REST API development, Docker, data analysis, business intelligence.

---

## Author

Built by Sahil Das — Data Science & AI Engineering
