# RetailIQ — Smart Retail Intelligence Platform

> An end-to-end AI-powered retail analytics platform built with SQL, RAG, multimodal AI, and machine learning.

---

## Live Demo

**API:** https://retail-iq-eta.vercel.app
**Chat UI:** localhost:3000 (run locally)  
**Inventory:** localhost:3000/inventory (run locally)

---

## Overview

RetailIQ is a production-grade retail intelligence platform that lets retail managers ask questions in plain English and get instant, data-backed answers — powered by live SQL queries, RAG document retrieval, and predictive ML models.

Built on 1.5 million rows of real Brazilian e-commerce data.

---

## Features

### AI Chat Analytics
- Ask any question about sales, revenue, customers, or delivery in plain English
- System automatically generates SQL, runs it, and returns a cited answer
- Collapsible SQL view shows the generated query
- Category badges show whether answer came from SQL or policy documents

### Inventory Management
- Full CRUD inventory system — add, update, delete products
- Real-time stock status — In Stock, Low Stock, Out of Stock
- Live KPI cards — total products, units, value, stock alerts
- Search and filter by category and status
- Low stock alerts with animated indicators

### Machine Learning
- XGBoost customer churn prediction model
- AUC-ROC score of 0.856
- Trained on 99,441 customer records
- MLflow experiment tracking

### RAG Engine
- Ingests retail policy documents
- Hybrid retrieval — semantic + keyword search
- Answers policy questions with source citations

### Multimodal Product Analyzer
- Analyzes product descriptions using AI
- Cross-references with SQL inventory data
- Generates business insights with data citations

---

## Tech Stack

| Layer | Technology |
|---|---|
| Database | PostgreSQL + pgvector |
| Cloud DB | Supabase |
| Data transformation | dbt |
| Machine learning | XGBoost, scikit-learn |
| Experiment tracking | MLflow |
| LLM | Groq — Llama 3.3 70B |
| Vision AI | Google Gemini Flash |
| RAG | LangChain + ChromaDB |
| Embeddings | sentence-transformers |
| API | FastAPI |
| Frontend | Next.js + Tailwind CSS |
| Containerisation | Docker |
| Deployment | Render + Vercel |
| Language | Python 3.11 + TypeScript |

---

## Dataset

**Olist Brazilian E-Commerce Dataset**
- 99,441 orders
- 1.5 million total rows across 9 tables
- Real anonymised transaction data 2016–2018

---

## Results

| Metric | Value |
|---|---|
| Total orders | 99,441 |
| Total revenue | R$15,843,553 |
| Average order value | R$160.58 |
| States covered | 27 |
| Churn model AUC | 0.856 |
| Champion customers | 24,107 |
| Peak revenue month | November 2017 — R$1.17M |

---

## Project Structure

```
retailiq/
├── data/           — Dataset loading scripts
├── dbt/            — dbt models, staging + marts
├── notebooks/      — EDA Jupyter notebooks + charts
├── ml/             — ML model training + MLflow
├── rag/            — RAG engine + document store
├── multimodal/     — Product analyzer
├── agent/          — LangGraph AI copilot
├── api/            — FastAPI backend
├── frontend/       — Next.js chat UI + inventory
└── tests/          — Unit tests (6/6 passing)
```

## Setup

```bash
git clone https://github.com/bidya108/Retail-IQ.git
cd Retail-IQ

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Start PostgreSQL
docker run -d --name retailiq-db \
  -e POSTGRES_USER=retailiq \
  -e POSTGRES_PASSWORD=retailiq123 \
  -e POSTGRES_DB=retailiq \
  -p 5432:5432 pgvector/pgvector:pg16

# Add API keys to .env
cp .env.example .env

# Run backend
uvicorn api.main:app --reload --port 8000

# Run frontend
cd frontend && npm install && npm run dev
```
## Live Demo

**Frontend:** https://retail-iq-eta.vercel.app  
**API:** https://retail-iq.onrender.com  
**API Docs:** https://retail-iq.onrender.com/docs

---

## API Endpoints

```bash
GET  /health         — Health check
GET  /stats          — Live KPI summary
POST /ask            — Ask any retail question
GET  /inventory      — Get all inventory
POST /inventory      — Add new product
PUT  /inventory/{sku} — Update stock
DELETE /inventory/{sku} — Delete product
GET  /inventory/stats/summary — Inventory KPIs
```

### Example

```bash
curl -X POST https://retail-iq.onrender.com/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What are our top 5 states by revenue?"}'
```

---

## Author

**Bidya Bharati Panda**  
