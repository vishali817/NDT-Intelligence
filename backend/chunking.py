
def chunk_documents(
    pages: list[dict],
    chunk_size: int = 500,
    overlap: int = 100
) -> list[dict]:
    """
    Split extracted PDF pages into overlapping word chunks.
    Preserve filename and page-number metadata.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

    chunks = []
    chunk_id = 0

    for page in pages:
        words = page["text"].split()

        start = 0

        while start < len(words):
            end = min(start + chunk_size, len(words))

            chunk_text = " ".join(words[start:end])

            chunks.append({
                "chunk_id": chunk_id,
                "text": chunk_text,
                "filename": page["filename"],
                "page_number": page["page_number"]
            })

            chunk_id += 1

            if end == len(words):
                break

            start = end - overlap

    return chunks
