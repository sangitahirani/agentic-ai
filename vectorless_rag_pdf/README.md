# Vector-less RAG for PDF

## Setup

1. Install dependencies:
pip install -r requirements.txt

2. Start Ollama (for local LLM):
ollama run llama3

3. Add your PDF as:
sample.pdf

4. Run:
python main.py

## Features
- No embeddings
- Uses BM25 retrieval
- Works with local LLM (Ollama)
