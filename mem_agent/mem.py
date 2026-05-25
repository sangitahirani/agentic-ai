from mem0 import Memory
import os
from dotenv import load_dotenv
load_dotenv()

import requests
import json
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams

# -----------------------------
# Qdrant Setup
# -----------------------------
QDRANT_COLLECTION = "mem1"
EMBED_DIM = 768  # nomic-embed-text output dim

client = QdrantClient(host="localhost", port=6333)
# client.delete_collection("mem1")
# Only create collection if it doesn't exist
existing_collections = [c.name for c in client.get_collections().collections]
if QDRANT_COLLECTION not in existing_collections:
    client.recreate_collection(
        collection_name=QDRANT_COLLECTION,
        vectors_config=VectorParams(size=EMBED_DIM, distance="Cosine")
    )
    print(f"Created new Qdrant collection '{QDRANT_COLLECTION}' with {EMBED_DIM}-D vectors.")
else:
    print(f"Qdrant collection '{QDRANT_COLLECTION}' already exists. Using existing memory.")

# -----------------------------
# LM Studio / Ollama Config
# -----------------------------
LM_STUDIO_URL = "http://localhost:1234/api/v1/chat"
MODEL_NAME = "google/gemma-3-4b"

def call_llm(prompt: str, system_prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "system_prompt": system_prompt,
        "input": prompt,
        "temperature": 0.0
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

# -----------------------------
# mem0 Config
# -----------------------------
config = {
    "version": "v1.1",
    "llm": {"provider": "ollama", "config": {"model": "gemma:2b"}},
    "embedder": {"provider": "ollama", "config": {"model": "nomic-embed-text"}},
    "vector_store": {"provider": "qdrant", "config": {"host": "localhost", "port": 6333, "collection_name": "mem1",}}
}

mem_client = Memory.from_config(config)
print(mem_client.get_all(user_id="hits"))
# mem_client.delete(memory_id="mem1")
# mem_client.delete_all(user_id="hits")
# mem_client.delete_all(user_id="piyush")
# Try to reset local state
# try: 
#     mem_client.reset()
#     print("mem0 state reset.")
# except Exception as e:
#     print("mem0 reset not available:", e)


# -----------------------------
# Main Loop
# -----------------------------
while True:
    user_query = input("\nEnter your query (or 'exit' to quit): ")
    if user_query.lower() in ["exit", "quit"]:
        break

    # 1️⃣ Add user query to memory first
    mem_client.add(
        user_id="hits",
        messages=[{"role": "user", "content": user_query}]
    )

    # 2️⃣ Retrieve assistant response
    response = call_llm(
        user_query,
        system_prompt="You are a helpful assistant that remembers past conversations from your memory."
    )

    # 3️⃣ Store assistant response in memory
    mem_client.add(
        user_id="hits",
        messages=[{"role": "assistant", "content": response}]
    )

    print("\nResponse from Memory Agent:")
    print(response)