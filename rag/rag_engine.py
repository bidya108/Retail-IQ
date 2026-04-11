import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from sqlalchemy import create_engine, text
import pandas as pd

load_dotenv()

# ── LLM ──
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

# ── Embeddings ──
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# ── Build vector store ──
def build_vectorstore():
    print("Building vector store...")
    loader = TextLoader("rag/docs/retail_policy.txt")
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    print(f"Created {len(chunks)} chunks")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory="rag/chroma_db"
    )
    print("Vector store ready!")
    return vectorstore

# ── SQL query ──
def query_sql(question):
    engine = create_engine('postgresql://retailiq:retailiq123@localhost:5432/retailiq')
    sql_prompt = f"""
You are a SQL expert. Write a PostgreSQL query for this question.
Table: fct_orders
Columns: order_id, customer_id, customer_city, customer_state, order_status,
         ordered_at, delivered_at, revenue, freight, total_revenue, item_count

Question: {question}

Return ONLY the SQL query, no explanation, no markdown, no backticks.
"""
    sql_query = llm.invoke(sql_prompt).content.strip()
    sql_query = sql_query.replace('```sql','').replace('```','').strip()
    print(f"\nGenerated SQL:\n{sql_query}")
    try:
        with engine.connect() as conn:
            result = pd.read_sql(text(sql_query), conn)
        return result
    except Exception as e:
        return f"SQL Error: {e}"

# ── RAG query ──
def query_docs(question, vectorstore):
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    
    prompt = PromptTemplate.from_template("""
You are a helpful retail analyst. Use the context to answer the question.
Cite which policy your answer comes from. If unsure, say so.

Context: {context}
Question: {question}

Answer:""")

    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain.invoke(question)

# ── Main ──
if __name__ == "__main__":
    vectorstore = build_vectorstore()

    print("\n" + "="*50)
    print("RetailIQ RAG Engine Ready")
    print("="*50)

    questions = [
        ("doc", "What is the return policy for electronics?"),
        ("sql", "Which state has the highest total revenue?"),
        ("doc", "How are customers classified in the loyalty program?"),
        ("sql", "How many orders were delivered in SP state?"),
    ]

    for q_type, question in questions:
        print(f"\nQ: {question}")
        if q_type == "doc":
            answer = query_docs(question, vectorstore)
            print(f"A (from docs): {answer}")
        else:
            result = query_sql(question)
            print(f"A (from SQL):\n{result}")
        print("-" * 40)