# NDT Intelligence — Document Q&A Assistant with Source Citations

An AI-powered document question-answering system that retrieves relevant information from Non-Destructive Testing (NDT) documents and generates answers grounded in the provided sources, with citations and answer verification.

## Project Overview

NDT Intelligence is a Retrieval-Augmented Generation (RAG) application designed to help users understand technical NDT documentation.

Users can upload PDF documents, ask questions in natural language, and receive answers based on the uploaded content. The system provides source references and verifies whether the generated answer is supported by the retrieved passages.

The project currently uses an IAEA guidebook titled *Guidebook for the Fabrication of Non-Destructive Testing (NDT) Test Specimens* (2001).

## System Architecture

![NDT Intelligence System Architecture](docs/NDT_Intelligence_Architecture.svg)

The architecture illustrates the document ingestion pipeline, semantic retrieval, Gemini-powered answer generation, citation validation, and LLM-based answer verification.

## Application Screenshots

### 1. Application Interface

The Streamlit interface provides an interactive chat experience with PDF upload functionality.

![NDT Intelligence Application Interface](docs/screenshots/application-interface.png)

### 2. Generated Answer with Source Citations

The application generates document-grounded answers using retrieved passages and provides source citations.

![Generated Answer](docs/screenshots/successful-answer.png)

### 3. Citation Validation and Source Verification

The system checks citation references and uses a second LLM call to assess whether the generated answer is supported by the retrieved document passages.

![Verification and Source Passages](docs/screenshots/verification-sources.png)

### 4. Handling Unsupported Questions

When the uploaded document does not contain sufficient information, the application abstains instead of generating an unsupported answer.

![Unsupported Question Handling](docs/screenshots/unsupported-question.png)

## Key Features

- **PDF Processing:** Extracts text and page information from PDF documents.
- **Text Chunking:** Splits extracted text into smaller overlapping chunks.
- **Semantic Search:** Uses sentence embeddings to retrieve relevant passages.
- **Vector Database:** Stores and searches document embeddings using ChromaDB.
- **AI-Generated Answers:** Uses Google Gemini to generate document-grounded responses.
- **Source Citations:** Includes source references such as `[S1]`, `[S2]`, and `[S3]`.
- **Citation Validation:** Checks whether citation IDs are valid and factual sentences contain citations.
- **Answer Verification:** Uses a second Gemini call to assess whether the answer is supported by the retrieved passages.
- **Unsupported Question Handling:** Refuses to answer when the retrieved content is insufficient.
- **Interactive Frontend:** Provides a Streamlit interface for PDF uploads and document-based conversations.
- **REST API:** Provides endpoints through FastAPI.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Backend | FastAPI |
| Frontend | Streamlit |
| PDF Processing | PyMuPDF |
| Text Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| Large Language Model | Google Gemini |
| Environment Variables | python-dotenv |
| API Testing | FastAPI Swagger UI |

## System Architecture

The application follows a Retrieval-Augmented Generation (RAG) architecture.

### Document Processing Pipeline

1. Upload a PDF document.
2. Extract text and page numbers using PyMuPDF.
3. Split extracted text into chunks.
4. Generate embeddings using Sentence Transformers.
5. Store chunks, embeddings, and metadata in ChromaDB.

### Question Answering Pipeline

1. User submits a question through the Streamlit interface.
2. Generate an embedding for the question.
3. Retrieve the top five relevant document chunks from ChromaDB.
4. Check retrieval distance against the configured threshold.
5. Generate an answer using Google Gemini and the retrieved passages.
6. Attach source citations to the generated answer.
7. Validate citation formatting and source IDs.
8. Use a second Gemini call to assess answer support.
9. Display the answer, verification status, and source passages.

The retrieval distance threshold is configured as 0.70. It is an application-specific filtering threshold, not a calibrated confidence probability.

## Project Structure

```text
NDT-Intelligence/
│
├── backend/
│   ├── __init__.py
│   ├── pdf_processor.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── rag_pipeline.py
│   ├── verification.py
│   ├── llm_service.py
│   ├── main.py
│   ├── evaluate.py
│   ├── inspect_document.py
│   ├── test_chunking.py
│   ├── test_embeddings.py
│   ├── test_vector_store.py
│   └── test_citations.py
│
├── frontend/
│   └── app.py
│
├── data/
│   └── documents/
│
├── evaluation/
│   ├── test_questions.json
│   └── results.csv
│
├── chroma_db/
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd NDT-Intelligence
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API Key

Create a `.env` file in the project's root directory.

Add your Google Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Get an API key through Google AI Studio:

https://aistudio.google.com/

**Important:** Never upload your actual `.env` file or API key to GitHub.

## Running the Application

Run all commands from the main project directory.

### 1. Start the FastAPI Backend

Open a terminal, activate the virtual environment, and execute:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

### 2. Start the Streamlit Frontend

Open a second terminal, navigate to the project directory, and activate the same virtual environment.

Execute:

```bash
python -m streamlit run frontend/app.py
```

Open the application:

http://localhost:8501

### 3. Upload a PDF

Use the PDF upload option in the Streamlit sidebar to upload an NDT document.

The backend extracts the text, generates chunks and embeddings, and stores them in ChromaDB.

### 4. Ask Questions

Enter a question in the chat interface.

The application retrieves relevant passages and generates a cited answer. You can also inspect the source passages and verification result.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Checks backend availability |
| POST | `/upload` | Uploads and processes a PDF |
| POST | `/ask` | Accepts a question and returns a document-grounded answer |

## Evaluation

The application was evaluated using a dataset of 20 questions:

- 15 answerable questions.
- 5 unanswerable questions.

The evaluation covers answerability, citation validity, and the second-LLM verification status.

### Final Evaluation Results

| Evaluation Metric | Result |
|---|---:|
| Total Questions | 20 |
| Successful Runs | 20 |
| Answerability Accuracy | 100% |
| Citation Validity Rate | 100% |
| Verification Supported Rate | 100% |
| API Errors | 0 |

All 15 answerable questions received answers, and all 5 unanswerable questions were correctly refused in this evaluation.

**Evaluation limitation:** These results are based on the current 20-question test dataset and one NDT guidebook. Citation validation checks citation structure and source IDs; the second LLM provides a support assessment but does not guarantee factual correctness.

### Run the Evaluation

From the project root, execute:

```bash
python -m backend.evaluate
```

The evaluation reads questions from:

```text
evaluation/test_questions.json
```

Results are saved to:

```text
evaluation/results.csv
```

Gemini API rate limits may affect evaluation runtime.

## Current Scope and Future Improvements

The current implementation demonstrates document-grounded question answering using a PDF, semantic retrieval, source citations, and LLM-based verification.

Potential future improvements include:

- Support for multiple PDF documents and document management.
- OCR support for scanned PDF documents.
- Hybrid search combining keyword and semantic retrieval.
- Improved retrieval ranking and confidence calibration.
- Stronger semantic citation and factual consistency checks.
- More extensive evaluation datasets.
- Better handling of API rate limits and temporary service failures.
- Deployment to a cloud hosting platform.

## Project Objective

The objective of NDT Intelligence is to make technical NDT documentation easier to access and understand through AI-powered document retrieval and question answering, while reducing unsupported or fabricated responses through source-grounded generation and verification.

---

**Developed using Python, Retrieval-Augmented Generation (RAG), Google Gemini, FastAPI, Streamlit, Sentence Transformers, and ChromaDB.**