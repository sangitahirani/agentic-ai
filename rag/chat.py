from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
from langchain_qdrant import QdrantVectorStore 

load_dotenv()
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


# Take user query, retrieve relevant chunks from vector store, and return them
def retrieve_relevant_chunks(query, top_k=5):
    relevant_chunks = vector_store.similarity_search(
        query=query,
        k=top_k
    )
    return relevant_chunks


user_query = "What is Node.js and how does it work?"
relevant_chunks = retrieve_relevant_chunks(user_query)
print(f"Top {len(relevant_chunks)} relevant chunks for the query: '{user_query}'\n")
for i, chunk in enumerate(relevant_chunks):
    print(f"Chunk {i+1}:\n{chunk.page_content[:500]}...\n")