"""
Document Ingestion Script
Processes PDF documents and builds the knowledge base
"""

import os
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma

def ingest_documents():
    """Ingest all PDFs in the current directory"""
    print("[*] Starting document ingestion...")
    
    # Configuration
    db_path = "./db"
    chunk_size = 700
    chunk_overlap = 70
    
    # Find all PDF files
    pdf_files = list(Path(".").glob("*.pdf"))
    
    if not pdf_files:
        print("[!] No PDF files found in current directory")
        return
    
    print(f"[*] Found {len(pdf_files)} PDF file(s)")
    
    all_docs = []
    
    # Load each PDF (or text file with .pdf extension)
    for pdf_file in pdf_files:
        print(f"[*] Loading: {pdf_file.name}")
        try:
            # Try as PDF first
            try:
                loader = PyPDFLoader(str(pdf_file))
                docs = loader.load()
            except:
                # If PDF fails, try as text file
                print(f"    [*] Trying as text file...")
                from langchain_core.documents import Document
                with open(pdf_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Split into pages (by double newlines or sections)
                    pages = content.split('\n\n')
                    docs = [Document(page_content=page, metadata={"page": i}) for i, page in enumerate(pages) if page.strip()]
            
            # Determine scope based on filename
            scope = "Internal Policy" if "internal" in pdf_file.name.lower() else "External Regulation"
            
            # Add metadata
            for doc in docs:
                if "source" not in doc.metadata:
                    doc.metadata["source"] = pdf_file.name
                doc.metadata["scope"] = scope
                doc.metadata["file_path"] = str(pdf_file)
            
            all_docs.extend(docs)
            print(f"    [+] Loaded {len(docs)} pages/chunks")
        except Exception as e:
            print(f"    [!] Error loading {pdf_file.name}: {e}")
    
    if not all_docs:
        print("[!] No documents loaded")
        return
    
    print(f"\n[*] Total pages loaded: {len(all_docs)}")
    
    # Split into chunks
    print("[*] Splitting documents into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    chunks = text_splitter.split_documents(all_docs)
    print(f"    [+] Created {len(chunks)} chunks")
    
    # Create embeddings and vector store
    print("[*] Generating embeddings...")
    embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Remove existing database if it exists
    if os.path.exists(db_path):
        import shutil
        import time
        try:
            shutil.rmtree(db_path)
            print(f"    [-] Removed existing database")
        except PermissionError:
            print(f"    [!] Warning: Could not remove existing database (may be in use)")
            print(f"    [!] Attempting to close database connections...")
            time.sleep(2)  # Wait a moment
            try:
                shutil.rmtree(db_path)
                print(f"    [-] Removed existing database (retry successful)")
            except PermissionError:
                print(f"    [!] Database still locked. Please close the Streamlit app first.")
                print(f"    [!] Creating backup database with timestamp...")
                import datetime
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                db_path = f"./db_backup_{timestamp}"
                print(f"    [+] Using backup path: {db_path}")
        except Exception as e:
            print(f"    [!] Error removing database: {e}")
            return
    
    print("[*] Creating vector store...")
    db = Chroma.from_documents(chunks, embeddings, persist_directory=db_path)
    print(f"    [+] Vector store created at: {db_path}")
    
    # Summary
    print("\n" + "="*50)
    print("[+] Ingestion Complete!")
    print(f"    Total chunks: {len(chunks)}")
    print(f"    Database location: {db_path}")
    print("="*50)

if __name__ == "__main__":
    ingest_documents()

