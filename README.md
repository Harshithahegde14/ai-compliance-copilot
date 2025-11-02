# 🛡️ AI Compliance Co-pilot

A sophisticated, enterprise-grade AI assistant for regulatory compliance management. Built with advanced RAG (Retrieval-Augmented Generation) technology to help financial institutions navigate complex regulations and internal policies.

## ✨ Features

### 🧠 Advanced AI Capabilities
- **Intelligent Query Processing**: Automatic query cleaning, acronym expansion, and typo correction
- **Hybrid Retrieval**: Combines vector search with fuzzy matching for maximum accuracy
- **Scope Detection**: Automatically detects if questions are about internal policies, external regulations, or both
- **Compare Mode**: Specialized mode for gap analysis and policy comparison
- **Answer Validation**: Built-in guardrails to prevent hallucinations

### 💻 Modern Web Interface
- **Beautiful UI**: Gradient designs, smooth animations, and professional styling
- **Multi-Page Navigation**: Chat, History, Resources, and Settings pages
- **Interactive Chat**: Real-time conversation with styled message bubbles
- **Smart Citations**: Clickable source references with page numbers
- **Follow-up Suggestions**: Context-aware follow-up questions
- **Feedback System**: Built-in feedback logging for continuous improvement

### 🔒 Security & Privacy
- **100% Local Processing**: All AI processing happens locally using Ollama
- **No Data Leakage**: Sensitive internal policies never leave your infrastructure
- **Audit Trail**: Complete query history and feedback logging

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Ollama installed and running with LLaMA 3.1 model
- PDF documents for ingestion

### Installation

1. **Clone or navigate to the project directory**
```bash
cd ai_compliance_assistant
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Install Ollama and pull the model** (if not already done)
```bash
# Install Ollama from https://ollama.ai
ollama pull llama3.1
```

4. **Ingest your documents**
```bash
python ingest.py
```

5. **Launch the application**
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
ai_compliance_assistant/
├── app.py                 # Main Streamlit application
├── main.py                # Original RAG pipeline (reference)
├── ingest.py              # Document ingestion script
├── requirements.txt       # Python dependencies
├── src/
│   ├── rag_pipeline.py   # Advanced RAG pipeline backend
│   └── utils.py          # Utility functions (history, feedback)
├── db/                    # Vector database (created after ingestion)
├── history.jsonl          # Query history (auto-generated)
└── feedback_log.csv       # User feedback log (auto-generated)
```

## 🎯 Usage Guide

### Adding New Documents

1. Place PDF files in the project root directory
2. Use the Admin Tools section in the sidebar:
   - Upload a PDF file
   - Select document scope (Internal Policy or External Regulation)
   - Click "Rebuild Knowledge Base"
3. Run `python ingest.py` to process the new documents

### Asking Questions

Simply type your question in the chat input. The AI will:
- Understand the context (internal/external/both)
- Detect if you want a comparison
- Retrieve relevant documents
- Generate a comprehensive answer with citations

**Example Questions:**
- "What is the LTV ratio requirement according to RBI?"
- "Compare our internal KYC process with RBI regulations"
- "What are the differences between our policy and the circular?"

### Viewing History

Navigate to the "📊 History" page to see:
- All past queries with timestamps
- Query metadata (mode, scope, confidence)
- Answer previews

### Managing Settings

The "⚙️ Settings" page allows you to:
- Toggle LLM features on/off
- Enable/disable fuzzy search
- Check system status
- Reinitialize the pipeline

## 🔧 Advanced Configuration

### RAG Pipeline Settings

Edit `src/rag_pipeline.py` to modify:
- `ENABLE_LLM`: Enable/disable LLM synthesis
- `ENABLE_LLM_RERANK`: Enable LLM-based reranking
- `ENABLE_FUZZY`: Enable fuzzy search matching
- Acronym dictionary for query expansion

### Custom Styling

The CSS is embedded in `app.py`. Look for the `load_custom_css()` function to customize colors, fonts, and animations.

## 🏗️ Architecture

### Backend (`src/rag_pipeline.py`)
- **Query Processing**: Cleaning, expansion, scope/mode detection
- **Hybrid Retrieval**: Vector search + fuzzy matching
- **LLM Synthesis**: Optional answer generation with validation
- **Citation Generation**: Source attribution with confidence scores

### Frontend (`app.py`)
- **Multi-page Streamlit app** with modern UI
- **Real-time chat interface**
- **History management**
- **Feedback system**
- **Admin tools**

## 📊 System Requirements

- **RAM**: Minimum 8GB (16GB recommended for large document sets)
- **Storage**: ~500MB for base installation + document storage
- **CPU**: Multi-core recommended for faster embeddings

## 🐛 Troubleshooting

### LLM Not Connecting
- Ensure Ollama is running: `ollama serve`
- Verify model is installed: `ollama list`
- Check if model name matches in `rag_pipeline.py` (default: "llama3.1")

### Documents Not Loading
- Check PDF file paths
- Verify PDF files are not corrupted
- Ensure you've run `python ingest.py` after adding documents

### Vector Store Errors
- Delete `./db` folder and re-run `ingest.py`
- Check disk space availability
- Verify ChromaDB installation

## 📝 License

This project is provided as-is for internal use.

## 🙏 Acknowledgments

Built with:
- [Streamlit](https://streamlit.io) - Web framework
- [LangChain](https://langchain.com) - LLM framework
- [ChromaDB](https://www.trychroma.com) - Vector database
- [Ollama](https://ollama.ai) - Local LLM runtime
- [Sentence Transformers](https://www.sbert.net) - Embeddings

---

**Made with ❤️ for Compliance Teams**

