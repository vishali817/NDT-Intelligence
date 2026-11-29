
from backend.pdf_processor import extract_text_from_pdf
from backend.chunking import chunk_documents
from backend.embeddings import generate_embeddings

# Step 1: Extract PDF text
pages = extract_text_from_pdf("data/documents/ndt.pdf")

# Step 2: Generate chunks
chunks = chunk_documents(pages, chunk_size=500, overlap=100)

# Step 3: Extract chunk text
texts = [chunk["text"] for chunk in chunks]

# Step 4: Generate embeddings
embeddings = generate_embeddings(texts)

print("\nEmbedding generation completed!")
print("Total chunks:", len(chunks))
print("Embedding shape:", embeddings.shape)
print("Vector dimensions:", embeddings.shape[1])
