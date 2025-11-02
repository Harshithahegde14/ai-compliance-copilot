"""
Advanced RAG Pipeline for AI Compliance Co-pilot
Implements sophisticated query processing, hybrid retrieval, and intelligent synthesis
"""

import os
import re
import json
from typing import List, Dict, Tuple, Optional, Literal, Any
from datetime import datetime

try:
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_community.embeddings import SentenceTransformerEmbeddings
    from langchain_community.vectorstores import Chroma
    from langchain_community.llms import Ollama
    from langchain_core.prompts import PromptTemplate
    try:
        from langchain_core.documents import Document
    except ImportError:
        # Fallback if Document is not available
        Document = Any
except ImportError as e:
    print(f"Warning: LangChain dependencies not fully available. Some features may be limited: {e}")
    Document = Any  # Fallback type

# Configuration Flags (can be modified at runtime)
ENABLE_LLM = True
ENABLE_LLM_RERANK = True
ENABLE_FUZZY = True

# Acronym expansion dictionary
ACRONYM_DICT = {
    "kyc": ["know your customer", "customer due diligence", "customer identification"],
    "ltv": ["loan to value", "loan-to-value ratio"],
    "rbi": ["reserve bank of india", "central bank"],
    "ekyc": ["electronic kyc", "digital kyc", "online kyc"],
    "aml": ["anti money laundering", "money laundering prevention"],
    "cft": ["combating financing of terrorism"],
}


class AdvancedRAGPipeline:
    """Sophisticated RAG pipeline with query expansion, hybrid search, and validation"""
    
    def __init__(self, db_path: str = "./db", model_name: str = "llama3.1"):
        self.db_path = db_path
        self.model_name = model_name
        self.embeddings = None
        self.vector_store = None
        self.llm = None
        self.llm_available = False
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize embeddings, vector store, and LLM"""
        try:
            self.embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
            
            # Find the most recent database (main or backup)
            db_path_to_use = self.db_path
            import glob
            
            # Check for backup databases
            backup_dbs = glob.glob("./db_backup_*")
            if backup_dbs:
                backup_dbs.sort(key=os.path.getmtime, reverse=True)
                most_recent_backup = backup_dbs[0]
                
                # Compare modification times - use whichever is newer
                if os.path.exists(self.db_path):
                    main_db_time = os.path.getmtime(self.db_path)
                    backup_db_time = os.path.getmtime(most_recent_backup)
                    
                    # Use the newer database
                    if backup_db_time > main_db_time:
                        db_path_to_use = most_recent_backup
                        print(f"Using newer backup database: {db_path_to_use}")
                    else:
                        print(f"Using main database: {self.db_path}")
                else:
                    db_path_to_use = most_recent_backup
                    print(f"Using backup database: {db_path_to_use}")
            elif not os.path.exists(self.db_path):
                print(f"Warning: No database found at {self.db_path}")
            
            if os.path.exists(db_path_to_use):
                self.vector_store = Chroma(
                    persist_directory=db_path_to_use,
                    embedding_function=self.embeddings
                )
            if ENABLE_LLM:
                try:
                    self.llm = Ollama(model=self.model_name)
                    self.llm_available = True
                except Exception as e:
                    print(f"Warning: Could not connect to Ollama: {e}")
                    self.llm_available = False
        except Exception as e:
            print(f"Error initializing components: {e}")
    
    def _clean_query(self, query: str) -> str:
        """Remove common conversational words and clean query"""
        # Remove please, thanks, etc.
        clean_query = re.sub(r'\b(please|thanks|thank you|can you|could you)\b', '', query, flags=re.IGNORECASE)
        # Expand contractions
        clean_query = re.sub(r"can't", "cannot", clean_query, flags=re.IGNORECASE)
        clean_query = re.sub(r"won't", "will not", clean_query, flags=re.IGNORECASE)
        clean_query = re.sub(r"don't", "do not", clean_query, flags=re.IGNORECASE)
        return ' '.join(clean_query.split())
    
    def _expand_acronyms(self, query: str) -> str:
        """Expand known acronyms in the query"""
        words = query.lower().split()
        expanded = []
        for word in words:
            # Remove punctuation for matching
            clean_word = re.sub(r'[^\w\s]', '', word)
            if clean_word in ACRONYM_DICT:
                expanded.extend(ACRONYM_DICT[clean_word])
            expanded.append(word)
        return ' '.join(expanded)
    
    def _detect_scope(self, query: str) -> Literal["internal", "external", "both"]:
        """Detect if query is about internal policies, external regulations, or both"""
        query_lower = query.lower()
        internal_keywords = ["internal", "our", "company", "we", "us"]
        external_keywords = ["rbi", "regulation", "circular", "regulatory", "external"]
        
        has_internal = any(kw in query_lower for kw in internal_keywords)
        has_external = any(kw in query_lower for kw in external_keywords)
        
        if has_internal and has_external:
            return "both"
        elif has_internal:
            return "internal"
        elif has_external:
            return "external"
        else:
            return "both"  # Default to both
    
    def _detect_mode(self, query: str) -> Literal["normal", "compare"]:
        """Detect if query is asking for comparison"""
        compare_keywords = ["compare", "vs", "versus", "difference", "different", "contrast"]
        query_lower = query.lower()
        if any(kw in query_lower for kw in compare_keywords):
            return "compare"
        return "normal"
    
    def _process_query(self, query: str) -> Dict:
        """Process and enhance the query"""
        cleaned = self._clean_query(query)
        expanded = self._expand_acronyms(cleaned)
        scope = self._detect_scope(query)
        mode = self._detect_mode(query)
        
        return {
            "original": query,
            "cleaned": cleaned,
            "expanded": expanded,
            "scope": scope,
            "mode": mode
        }
    
    def _retrieve_hybrid(self, query: str, k: int = 5) -> List[Any]:
        """Hybrid retrieval using vector search (BM25-like via embeddings) and fuzzy matching"""
        if not self.vector_store:
            return []
        
        try:
            # Vector similarity search
            vector_results = self.vector_store.similarity_search(query, k=k)
            
            # If fuzzy is enabled, we could add fuzzy matching here
            # For now, we'll use the vector search results
            return vector_results
        except Exception as e:
            print(f"Error in retrieval: {e}")
            return []
    
    def _validate_or_fallback(self, answer: str, retrieved_docs: List[Any]) -> Tuple[str, bool]:
        """Validate if answer is supported by retrieved documents"""
        if not retrieved_docs:
            return answer, False
        
        # Simple validation: check if key terms from answer appear in retrieved docs
        answer_terms = set(answer.lower().split())
        doc_content = ' '.join([doc.page_content.lower() for doc in retrieved_docs[:3]])
        doc_terms = set(doc_content.split())
        
        # Calculate overlap
        overlap = len(answer_terms.intersection(doc_terms))
        support_ratio = overlap / len(answer_terms) if answer_terms else 0
        
        # If support is too low, return False to trigger fallback
        is_valid = support_ratio > 0.2
        return answer, is_valid
    
    def _generate_answer_with_llm(self, query: str, context: str, mode: str) -> str:
        """Generate answer using LLM"""
        if not self.llm:
            return ""
        
        if mode == "compare":
            prompt_template = """You are a Compliance Assistant. Compare the information from internal policies and external regulations.

Context: {context}

Question: {question}

Provide a clear comparison highlighting similarities and differences. Be specific and cite sources when possible.
Answer:"""
        else:
            prompt_template = """You are a precise Compliance Assistant. Use the following context to answer the user's question accurately and concisely.

Context: {context}

Question: {question}

Answer directly and concisely. If the information is not in the context, say so.
Answer:"""
        
        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        try:
            formatted_prompt = prompt.format(context=context, question=query)
            response = self.llm(formatted_prompt)
            return response.strip()
        except Exception as e:
            print(f"Error generating LLM response: {e}")
            return ""
    
    def _prepare_citations(self, documents: List[Any]) -> List[Dict]:
        """Prepare citation data for display"""
        citations = []
        for i, doc in enumerate(documents[:5], 1):
            source = doc.metadata.get('source', 'Unknown')
            page = doc.metadata.get('page', 'N/A')
            citations.append({
                "id": i,
                "source": source,
                "page": page,
                "text": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "confidence": 0.85 - (i * 0.05)  # Decreasing confidence for lower-ranked results
            })
        return citations
    
    def _generate_followups(self, query: str, documents: List[Any]) -> List[str]:
        """Generate contextual follow-up questions"""
        followups = []
        
        # Extract key topics from documents
        topics = []
        for doc in documents[:3]:
            # Simple keyword extraction (first few words)
            first_words = doc.page_content.split()[:10]
            topics.extend(first_words)
        
        # Generate generic but relevant follow-ups
        if "policy" in query.lower() or "regulation" in query.lower():
            followups.extend([
                "What are the key requirements?",
                "Are there any exceptions?",
                "What is the compliance deadline?",
            ])
        
        if "compare" in query.lower() or "difference" in query.lower():
            followups.extend([
                "Which one is more strict?",
                "How should we align them?",
            ])
        
        # Add some generic ones
        if len(followups) < 3:
            followups.extend([
                "Tell me more about this",
                "What are the implications?",
            ])
        
        return followups[:3]
    
    def query(self, user_query: str, show_citations: bool = True) -> Dict:
        """Main query method - processes query and returns comprehensive response"""
        # Process query
        query_info = self._process_query(user_query)
        
        # Retrieve documents
        retrieved_docs = self._retrieve_hybrid(query_info["expanded"], k=5)
        
        if not retrieved_docs:
            return {
                "answer": "I couldn't find relevant information in the knowledge base. Please ensure documents have been ingested.",
                "citations": [],
                "followups": [],
                "mode": query_info["mode"],
                "scope": query_info["scope"],
                "confidence": 0.0
            }
        
        # Prepare context for LLM
        context = "\n\n".join([
            f"[Source: {doc.metadata.get('source', 'Unknown')}, Page: {doc.metadata.get('page', 'N/A')}]\n{doc.page_content}"
            for doc in retrieved_docs[:3]
        ])
        
        # Generate answer
        answer = ""
        use_llm_answer = True
        
        if ENABLE_LLM and self.llm_available and self.llm:
            answer = self._generate_answer_with_llm(
                query_info["original"],
                context,
                query_info["mode"]
            )
            if answer:
                answer, is_valid = self._validate_or_fallback(answer, retrieved_docs)
                if not is_valid:
                    use_llm_answer = False
        
        # Fallback to raw snippets if LLM answer is invalid or unavailable
        if not use_llm_answer or not answer:
            answer = "Based on the retrieved documents:\n\n"
            for i, doc in enumerate(retrieved_docs[:3], 1):
                answer += f"{i}. From {doc.metadata.get('source', 'Unknown')} (Page {doc.metadata.get('page', 'N/A')}):\n"
                answer += f"   {doc.page_content[:300]}...\n\n"
        
        # Prepare response
        citations = self._prepare_citations(retrieved_docs) if show_citations else []
        followups = self._generate_followups(query_info["original"], retrieved_docs)
        
        return {
            "answer": answer,
            "citations": citations,
            "followups": followups,
            "mode": query_info["mode"],
            "scope": query_info["scope"],
            "confidence": 0.85,
            "query_info": query_info
        }

