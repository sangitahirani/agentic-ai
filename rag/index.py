from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore 
from dotenv import load_dotenv


load_dotenv()
pdf_path = Path(__file__).parent / "nodejs.pdf"


# Load this file in pythin

loader = PyPDFLoader(file_path= str(pdf_path))
docs = loader.load()

print(docs[10].page_content[:500])

# Split docs into smaller chunks for better retrieval and embedding
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=400)
chunks = text_splitter.split_documents(docs)
print(f"Total chunks created: {len(chunks)}")
print(chunks[10].page_content[:500])


# Clean chunks
clean_chunks = [
    c for c in chunks
    if isinstance(c.page_content, str) and c.page_content.strip()
]
# vectorize the chunks using OpenAI embeddings
# embeddings = OpenAIEmbeddings(
#     model="text-embedding-3-large",
#     # With the `text-embedding-3` class
#     # of models, you can specify the size
#     # of the embeddings you want returned.
#     # dimensions=1024
# )
# 🔥 LM Studio Embeddings (OpenAI-compatible)
embeddings = OpenAIEmbeddings(
    model="text-embedding-nomic-embed-text-v1.5",   # must match LM Studio model name
    base_url="http://localhost:1234/v1" ,
    check_embedding_ctx_length=False
)


vector_store = QdrantVectorStore.from_documents(
    documents=clean_chunks,
    embedding=embeddings,
    collection_name="nodejs_docs",
    url="http://localhost:6333"
)

print("Vector store created and data inserted successfully!")