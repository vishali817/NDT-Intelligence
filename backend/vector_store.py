
import chromadb
from pathlib import Path


DB_PATH = Path("chroma_db")

# Initialize persistent ChromaDB client
client = chromadb.PersistentClient(path=str(DB_PATH))

# Create or retrieve collection
collection = client.get_or_create_collection(
    name="ndt_documents",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(chunks: list[dict], embeddings):
    """
    Store text chunks, embeddings and metadata in ChromaDB.
    """

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count must match.")

    if not chunks:
        raise ValueError("No chunks provided.")

    ids = [
        f"{chunk['filename']}_{chunk['chunk_id']}"
        for chunk in chunks
    ]

    documents = [chunk["text"] for chunk in chunks]

    metadatas = [
        {
            "filename": chunk["filename"],
            "page_number": chunk["page_number"],
            "chunk_id": chunk["chunk_id"]
        }
        for chunk in chunks
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )

    return collection.count()


def search_chunks(query_embedding, top_k: int = 3):
    """
    Retrieve the most relevant text chunks.
    """

    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=min(top_k, total_chunks)
    )

    retrieved_chunks = []

    for i in range(len(results["ids"][0])):
        retrieved_chunks.append({
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        })

    return retrieved_chunks
