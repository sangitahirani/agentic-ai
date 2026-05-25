import requests
import json
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Qdrant
from langchain.memory.vectorstore import VectorStoreRetrieverMemory
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from dotenv import load_dotenv


load_dotenv()
# from langchain_openai import OpenAIEmbeddings
# -----------------------------
# LM Studio Config
# -----------------------------
LM_STUDIO_URL = "http://localhost:1234/api/v1/chat"
MODEL_NAME = "google/gemma-3-4b"

# -----------------------------
# Call LM Studio
# -----------------------------
def call_llm(prompt: str, system_prompt: str) -> str:
    payload = {
        "model": MODEL_NAME,
        "system_prompt": system_prompt,
        "input": prompt,
        "temperature": 0.2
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
# Embedding Model (LOCAL)
# -----------------------------
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# -----------------------------
# Qdrant Setup
# -----------------------------
client = QdrantClient(host="localhost", port=6333)

collection_name = "langchain_memory"

# Create collection if it doesn't exist
collections = [c.name for c in client.get_collections().collections]

if collection_name not in collections:
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(
            size=384,  # all-MiniLM-L6-v2 embedding size
            distance=Distance.COSINE,
        ),
    )

# embeddings = OpenAIEmbeddings(
#     model="text-embedding-nomic-embed-text-v1.5",   # must match LM Studio model name
#     base_url="http://localhost:1234/v1" ,
#     check_embedding_ctx_length=False
# )
# Connect LangChain to Qdrant
vectorstore = Qdrant(
    client=client,
    collection_name=collection_name,
    embeddings=embeddings,
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

memory = VectorStoreRetrieverMemory(retriever=retriever)

# -----------------------------
# Chat Loop
# -----------------------------
print("AI Assistant with Persistent Memory (type 'exit' to quit)")

while True:
    user_query = input("\nYou: ")

    if user_query.lower() == "exit":
        break

    # Retrieve past relevant memories
    past_memories = memory.load_memory_variables({"input": user_query})
    context = past_memories.get("history", "")

    enhanced_prompt = f"""
You are a helpful AI assistant.

Relevant past memory:
{context}

Current user question:
{user_query}

Answer clearly and concisely.
"""

    response = call_llm(
        enhanced_prompt,
        "You are a helpful and intelligent assistant."
    )

    print("\nAssistant:", response)

    # Save new interaction to memory
    memory.save_context(
        {"input": user_query},
        {"output": response}
    )

print("\nMemory session ended.")
