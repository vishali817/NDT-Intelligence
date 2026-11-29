
from pathlib import Path
import pymupdf


def extract_text_from_pdf(pdf_path: str) -> list[dict]:
    """
    Extract text from a PDF page by page.

    Returns:
        A list containing the extracted text, filename,
        and page number for each page.
    """
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    extracted_pages = []

    with pymupdf.open(pdf_path) as document:
        for page_number, page in enumerate(document, start=1):
            page_text = page.get_text("text").strip()

            if page_text:
                extracted_pages.append({
                    "text": page_text,
                    "filename": pdf_path.name,
                    "page_number": page_number
                })

    if not extracted_pages:
        raise ValueError(
            f"No extractable text found in {pdf_path.name}. "
            "The PDF may contain scanned images and require OCR."
        )

    return extracted_pages


if __name__ == "__main__":
    pdf_folder = Path("data/documents")

    pdf_files = list(pdf_folder.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found in data/documents/")
    else:
        for pdf_file in pdf_files:
            try:
                pages = extract_text_from_pdf(str(pdf_file))
                print(f"\nDocument: {pdf_file.name}")
                print(f"Pages with text: {len(pages)}")

                for page in pages[:2]:
                    print(f"\nPage {page['page_number']}:")
                    print(page["text"][:500])

            except Exception as error:
                print(f"Error processing {pdf_file.name}: {error}")
