from dotenv import load_dotenv
load_dotenv()
import requests
import json
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
from langchain_qdrant import QdrantVectorStore 

load_dotenv()

# -----------------------------
# LM Studio Config
# -----------------------------
LM_STUDIO_URL = "http://localhost:1234/api/v1/chat"
MODEL_NAME = "google/gemma-3-4b"

SYSTEM_PROMPT = """
You are a helpful assistant that answers user queries based on the provided context. Use the context to generate accurate and concise responses. If the context does not contain relevant information, respond with "I don't know". Always ensure your answers are based on the context and do not make assumptions.

"""
# -----------------------------
# Call LM Studio
# -----------------------------
def call_llm(prompt: str, system_prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "system_prompt": system_prompt,
        "input": prompt,
        "temperature": 0.0  # IMPORTANT for JSON stability
    }

    response = requests.post(
        LM_STUDIO_URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        timeout=120
    )

    response.raise_for_status()
    output = response.json()["output"]

    if isinstance(output, list):
        return output[0]["content"]

    return output


# 🔥 LM Studio Embeddings (OpenAI-compatible)
embeddings = OpenAIEmbeddings(
    model="text-embedding-nomic-embed-text-v1.5",   # must match LM Studio model name
    base_url="http://localhost:1234/v1" ,
    check_embedding_ctx_length=False
)

vector_store = QdrantVectorStore.from_existing_collection(
    embedding=embeddings,
    collection_name="nodejs_docs",
    url="http://localhost:6333"
)

def process_query(query:str):
    # Placeholder for processing the query
    print(f"Processing query: {query}")
    relevant_chunks = vector_store.similarity_search(
        query=query,
        # k=top_k
    )
    context = "\n\n".join([chunk.page_content for chunk in relevant_chunks])
    prompt = f"{SYSTEM_PROMPT}\n\nCONTEXT:\n{context}\n\nUSER QUERY:\n{query}"
    llm_output = call_llm(prompt, SYSTEM_PROMPT)
    return llm_output