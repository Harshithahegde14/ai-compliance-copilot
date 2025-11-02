# 🚀 Quick Setup Guide

## Step 1: Install Dependencies

Open your terminal/PowerShell in this directory and run:

```bash
pip install -r requirements.txt
```

This will install:
- Streamlit (web framework)
- LangChain (RAG framework)
- ChromaDB (vector database)
- Sentence Transformers (embeddings)
- And other required packages

## Step 2: Set Up Ollama (for LLM features)

The app uses Ollama to run the LLM locally. You need:

1. **Install Ollama** from https://ollama.ai (if not already installed)

2. **Start Ollama** - it should run automatically, but you can check with:
   ```bash
   ollama serve
   ```

3. **Download the LLaMA model**:
   ```bash
   ollama pull llama3.1
   ```

   This downloads about 4.7GB - it may take a few minutes.

   ✅ **Alternative**: If you want to skip LLM features for now, the app will still work but will show raw document snippets instead of synthesized answers.

## Step 3: Ingest Your Documents

You already have PDFs in the directory. Process them into the knowledge base:

```bash
python ingest.py
```

This will:
- Load your PDFs (`internal_loan_policy_v2.3.pdf` and `rbi_circular_2025.pdf`)
- Split them into chunks
- Generate embeddings
- Store them in the `./db` folder

⏱️ This takes 1-2 minutes depending on document size.

**Note**: I see you already have a `db` folder, but you should run this to ensure it's up-to-date with your current PDFs.

## Step 4: Launch the Application! 🎉

```bash
streamlit run app.py
```

The app will automatically open in your browser at `http://localhost:8501`

## Step 5: Try It Out!

1. **Ask a question** like:
   - "What is the LTV ratio requirement?"
   - "Compare our internal KYC process with RBI regulations"
   - "What are the differences between our policy and the circular?"

2. **Explore the features**:
   - Check out the History page
   - Try the Settings page
   - Upload new documents via Admin Tools
   - Toggle citations on/off

## 🐛 Troubleshooting

### If you see "LLM not connected" errors:
- Make sure Ollama is running: `ollama serve`
- Verify model is installed: `ollama list`
- The app will still work without LLM (showing raw snippets)

### If ingestion fails:
- Make sure PDFs are not corrupted
- Check that `pypdf` is installed: `pip install pypdf`
- Try deleting the `db` folder and re-running `ingest.py`

### If the app won't start:
- Check all dependencies: `pip list | grep streamlit`
- Make sure you're in the correct directory
- Check for Python version (3.8+ required)

## ✨ You're Ready!

Your fancy AI Compliance Co-pilot is ready to use! Enjoy the beautiful interface and powerful RAG capabilities.

