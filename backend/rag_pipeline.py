
import re

from backend.embeddings import generate_embeddings
from backend.vector_store import search_chunks
from backend.llm_service import generate_answer
from backend.verification import verify_answer


def validate_citations(answer: str, sources: list[dict]) -> list[str]:

    issues = []

    # An appropriate refusal does not require citations
    if answer.strip() == "The answer was not found in the provided documents.":
        return issues

    # Collect all available source IDs
    valid_source_ids = {
        source["source_id"] for source in sources
    }

    # Extract citation groups, including [S1, S2]
    citation_groups = re.findall(
        r"\[((?:S\d+)(?:\s*,\s*S\d+)*)\]",
        answer
    )

    cited_source_ids = set()

    for group in citation_groups:
        cited_source_ids.update(
            re.findall(r"S\d+", group)
        )

    # Check for invalid source IDs
    invalid_ids = cited_source_ids - valid_source_ids

    if invalid_ids:
        issues.append(
            "Invalid citation IDs: " + ", ".join(sorted(invalid_ids))
        )

    # Check whether factual sentences contain citations
    sentences = re.split(
        r"(?<=[.!?])\s+",
        answer
    )

    uncited_sentences = []

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        # Ignore headings and short labels
        # Ignore Markdown headings and section labels
        if sentence.startswith("#") or sentence.endswith(":"):
            continue

        # Ignore bold Markdown headings such as **For pipes:**
        if sentence.startswith("**") and sentence.endswith("**"):
            continue

        if len(sentence) < 20:
            continue

        # Check for at least one citation
        if not re.search(
            r"\[(?:S\d+)(?:\s*,\s*S\d+)*\]",
            sentence
        ):
            uncited_sentences.append(sentence[:100])

    if uncited_sentences:
        issues.append(
            "Some sentences do not contain citations: "
            + " | ".join(uncited_sentences[:3])
        )

    return issues


def answer_question(question: str, top_k: int = 5) -> dict:

    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    # Step 1: Generate query embedding
    query_embedding = generate_embeddings([question])[0]

    # Step 2: Retrieve relevant document chunks
    retrieved_chunks = search_chunks(
        query_embedding,
        top_k=top_k
    )

    if not retrieved_chunks:
        return {
            "answer": "The answer was not found in the provided documents.",
            "sources": [],
            "verification": {
                "status": "Not fully supported",
                "reason": "No supporting passages were retrieved."
            }
        }


    # Step 2.5: Check retrieval confidence

    RETRIEVAL_DISTANCE_THRESHOLD = 0.70

    best_distance = retrieved_chunks[0]["distance"]

    if best_distance > RETRIEVAL_DISTANCE_THRESHOLD:

        return {
            "answer": "The answer was not found in the provided documents.",
            "sources": [],
            "verification": {
                "status": "Supported",
                "reason": (
                    "The retrieved passages were not sufficiently "
                    "similar to the question. The system abstained "
                    "instead of generating an unsupported answer. "
                    f"Best cosine distance: {best_distance:.4f}"
                )
            }
        }


    # Step 3: Prepare context and source metadata
    context_parts = []
    sources = []

    for index, chunk in enumerate(retrieved_chunks, start=1):

        metadata = chunk["metadata"]
        source_id = f"S{index}"

        sources.append({
            "source_id": source_id,
            "filename": metadata["filename"],
            "page_number": metadata["page_number"],
            "text": chunk["text"],
            "distance": round(chunk["distance"], 4)
        })

        context_parts.append(
            f"""
[{source_id}]
Document: {metadata['filename']}
Page: {metadata['page_number']}
Content:
{chunk['text']}
"""
        )

    context = "\n\n".join(context_parts)

    # Step 4: Generate answer using Gemini
    answer = generate_answer(
        question=question,
        context=context
    )

    # Step 5: Verify answer using Gemini
    verification = verify_answer(
        question=question,
        answer=answer,
        sources=sources
    )

    
    # Step 6: Validate source citations

    citation_issues = validate_citations(
        answer=answer,
        sources=sources
    )

    if citation_issues:

        verification = {
            "status": "Not fully supported",
            "reason": "; ".join(citation_issues)
        }


    # Step 7: Return final result
    return {
        "answer": answer,
        "sources": sources,
        "verification": verification
    }


if __name__ == "__main__":

    question = "What are the common non-destructive testing methods?"

    result = answer_question(question)

    print("\nQUESTION:")
    print(question)

    print("\nGENERATED ANSWER:")
    print(result["answer"])

    print("\nRETRIEVED SOURCES:")

    for source in result["sources"]:

        print(
            f"\n[{source['source_id']}] "
            f"{source['filename']} - "
            f"Page {source['page_number']}"
        )

        print("Distance:", source["distance"])
        print("Excerpt:", source["text"][:300])

    print("\nVERIFICATION:")
    print("Status:", result["verification"]["status"])
    print("Reason:", result["verification"]["reason"])
