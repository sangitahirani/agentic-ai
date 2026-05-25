import pdfplumber
from rank_bm25 import BM25Okapi
import requests

# -----------------------------
# 1. Extract text from PDF
# -----------------------------
def extract_text(pdf_path):
    docs = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                docs.append({
                    "page": page_num + 1,
                    "content": text
                })
    return docs


# -----------------------------
# 2. Chunk text
# -----------------------------
def chunk_text(docs, chunk_size=150):
    chunks = []
    for doc in docs:
        words = doc["content"].split()
        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append({
                "page": doc["page"],
                "text": chunk
            })
    return chunks


# -----------------------------
# 3. Build BM25 index
# -----------------------------
def build_bm25(chunks):
    tokenized_chunks = [chunk["text"].lower().split() for chunk in chunks]
    bm25 = BM25Okapi(tokenized_chunks)
    return bm25, tokenized_chunks


# -----------------------------
# 4. Retrieve relevant chunks
# -----------------------------
def retrieve(query, bm25, chunks, top_k=3):
    tokenized_query = query.lower().split()
    scores = bm25.get_scores(tokenized_query)

    top_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )[:top_k]

    return [chunks[i] for i in top_indices]


# -----------------------------
# 5. Local LLM (Ollama)
# -----------------------------
def ask_llm(query, retrieved_chunks):
    context = "\n\n".join(
        [f"(Page {c['page']}) {c['text']}" for c in retrieved_chunks]
    )

    prompt = f"""
Answer using only this context:

{context}

Question: {query}
"""

    response = requests.post(
        "http://localhost:1234/v1/chat/completions",
        json={
            "model": "phi-3.1-mini-4k-instruct",
            "messages": [
                {"role": "system", "content": "Answer only from provided context."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3
        }
    )

    if response.status_code != 200:
        return f"Error: {response.text}"

    data = response.json()
    return data["choices"][0]["message"]["content"]


# -----------------------------
# 6. Main
# -----------------------------
def main():
    pdf_path = "/Users/skynetworktelevisionlimited/Downloads/genai-project/vectorless_rag_pdf/nodejs.pdf"

    print("Extracting PDF...")
    docs = extract_text(pdf_path)

    print("Chunking...")
    chunks = chunk_text(docs)

    print("Building BM25 index...")
    bm25, _ = build_bm25(chunks)

    while True:
        query = input("\nAsk a question (or 'exit'): ")
        if query.lower() == "exit":
            break

        retrieved = retrieve(query, bm25, chunks)

        print("\nRetrieved Chunks:")
        for r in retrieved:
            print(f"Page {r['page']} → {r['text'][:100]}...")

        answer = ask_llm(query, retrieved)

        print("\nAnswer:")
        print(answer)


if __name__ == "__main__":
    main()
