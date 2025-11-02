# main.py

import os
from langchain.document_loaders import PyPDFLoader # UPDATED: Using PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import SentenceTransformerEmbeddings
from langchain.vectorstores import Chroma
from langchain.llms import Ollama
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# --- 🧭 PHASE 1: CORE DATA PIPELINE (Foundation) ---
print("--- Phase 1: Building the Core Data Pipeline from PDFs ---")

# 1. Ingestion: Load the PDF documents
regulatory_loader = PyPDFLoader('./rbi_circular_2025.pdf')
regulatory_docs = regulatory_loader.load()
for doc in regulatory_docs:
    doc.metadata = {"source": "RBI Circular 2025"}

policy_loader = PyPDFLoader('./internal_loan_policy_v2.3.pdf')
policy_docs = policy_loader.load()
for doc in policy_docs:
    doc.metadata = {"source": "Internal Policy v2.3"}

# Combine all documents
all_docs = regulatory_docs + policy_docs
print(f"Loaded {len(all_docs)} pages from the PDFs.")

# 2. Chunking: Split documents into smaller segments
text_splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=70)
chunks = text_splitter.split_documents(all_docs)
print(f"Split documents into {len(chunks)} chunks.")

# 3. Embeddings & 4. Vector Store: Convert chunks to vectors and store them
embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
db = Chroma.from_documents(chunks, embeddings, persist_directory="./db")
print("✅ Phase 1 Complete: Knowledge base created from PDFs and stored in './db'.")


# --- 🧠 PHASE 2: RAG + REASONING LAYER ---
print("\n--- Phase 2: Building the RAG + Reasoning Layer ---")

# Connect to the local LLM running via Ollama
llm = Ollama(model="llama3.1")
print("Connected to local LLM: llama3.1")

# Load the persisted vector store
db_retriever = Chroma(persist_directory="./db", embedding_function=embeddings).as_retriever(search_kwargs={"k": 3})
print("Loaded knowledge base from './db' folder.")

# Create a custom prompt to guide the LLM
prompt_template = """
You are a precise Compliance Assistant. Use the following context to answer the user's question.
Your answer must be concise (1-2 sentences) and directly address the question.
After the answer, identify any conflicts or differences between the 'RBI Circular' and the 'Internal Policy' found in the context.

Context: {context}

Question: {question}

Answer:
Conflict Analysis:
"""
PROMPT = PromptTemplate(
    template=prompt_template, input_variables=["context", "question"]
)

# Create the RetrievalQA chain
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=db_retriever,
    return_source_documents=True,
    chain_type_kwargs={"prompt": PROMPT}
)
print("Created RAG chain with custom prompt.")

# Function to ask questions
def ask_question(query):
    print(f"\n❓ Query: {query}")
    response = qa_chain({"query": query})

    print("\n✅ Response:")
    print(response["result"].strip())

    print("\n🔍 Sources (Zero-Doubt Verification):")
    for source in response["source_documents"]:
        print(f"- Source: {source.metadata['source']}, Page: {source.metadata.get('page', 'N/A')}")
        # print(f"  Content: '{source.page_content[:150].replace('\n', ' ')}...'") # Optional: uncomment to see content

# --- Let's ask questions to test our system! ---
ask_question("What is the required LTV ratio according to the RBI and what is our internal policy on it?")
ask_question("Compare the RBI's rule on customer verification with our internal e-KYC process.")

print("\n✅ Phase 2 Complete: RAG + Reasoning Layer is functional with PDF data.")