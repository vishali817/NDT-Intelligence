
from backend.pdf_processor import extract_text_from_pdf
from backend.chunking import chunk_documents

# Extract PDF pages
pages = extract_text_from_pdf("data/documents/ndt.pdf")

# Generate chunks
chunks = chunk_documents(
    pages,
    chunk_size=500,
    overlap=100
)

print("Total PDF pages:", len(pages))
print("Total chunks generated:", len(chunks))

print("\nFirst chunk:")
print("Chunk ID:", chunks[0]["chunk_id"])
print("Filename:", chunks[0]["filename"])
print("Page:", chunks[0]["page_number"])
print("Text:", chunks[0]["text"][:500])
