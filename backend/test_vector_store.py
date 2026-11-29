
from backend.pdf_processor import extract_text_from_pdf
from backend.chunking import chunk_documents
from backend.embeddings import generate_embeddings
from backend.vector_store import store_chunks, search_chunks

# Step 1: Extract PDF
pages = extract_text_from_pdf("data/documents/ndt.pdf")

# Step 2: Generate chunks
chunks = chunk_documents(
    pages,
    chunk_size=500,
    overlap=100
)

# Step 3: Generate embeddings
texts = [chunk["text"] for chunk in chunks]
embeddings = generate_embeddings(texts)

# Step 4: Store in ChromaDB
total = store_chunks(chunks, embeddings)

print("\nChromaDB storage successful!")
print("Total stored chunks:", total)

# Step 5: Test semantic search
question = "What is non-destructive testing?"

query_embedding = generate_embeddings([question])[0]

results = search_chunks(query_embedding, top_k=3)

print("\nSearch question:", question)
print("\nRetrieved passages:")

for index, result in enumerate(results, start=1):
    metadata = result["metadata"]

    print(f"\nResult {index}")
    print("Filename:", metadata["filename"])
    print("Page:", metadata["page_number"])
    print("Distance:", round(result["distance"], 4))
    print("Text:", result["text"][:300])
