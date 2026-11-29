
from backend.pdf_processor import extract_text_from_pdf

PDF_PATH = "data/documents/ndt.pdf"

pages = extract_text_from_pdf(PDF_PATH)

print(f"\nTotal pages extracted: {len(pages)}")

print("\nDOCUMENT PAGE OVERVIEW")
print("=" * 60)

for page in pages:

    lines = [
        line.strip()
        for line in page["text"].splitlines()
        if line.strip()
    ]

    print(f"\nPage {page['page_number']}:")

    # Display the first few lines of each page
    for line in lines[:4]:
        print(line[:150])
