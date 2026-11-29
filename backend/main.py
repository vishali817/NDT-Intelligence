
from pathlib import Path
import shutil

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

from backend.pdf_processor import extract_text_from_pdf
from backend.chunking import chunk_documents
from backend.embeddings import generate_embeddings
from backend.vector_store import store_chunks
from backend.rag_pipeline import answer_question


app = FastAPI(
    title="NDT Intelligence API",
    description="Document Q&A Assistant with Source Citations",
    version="1.0.0"
)

DOCUMENT_DIR = Path("data/documents")
DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)


class QuestionRequest(BaseModel):
    question: str


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "NDT Intelligence API is running"
    }


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    safe_filename = Path(file.filename).name
    file_path = DOCUMENT_DIR / safe_filename

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        pages = extract_text_from_pdf(str(file_path))

        chunks = chunk_documents(
            pages,
            chunk_size=500,
            overlap=100
        )

        texts = [chunk["text"] for chunk in chunks]

        embeddings = generate_embeddings(texts)

        total_chunks = store_chunks(chunks, embeddings)

        return {
            "message": "PDF uploaded and processed successfully",
            "filename": safe_filename,
            "pages_processed": len(pages),
            "chunks_generated": len(chunks),
            "total_chunks_in_database": total_chunks
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    finally:
        await file.close()


@app.post("/ask")
def ask_question(request: QuestionRequest):

    try:
        result = answer_question(request.question)

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
