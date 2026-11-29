
from sentence_transformers import SentenceTransformer
import numpy as np


# Load the pretrained embedding model
MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts: list[str]) -> np.ndarray:
    """
    Convert a list of text passages into numerical embeddings.
    """

    if not texts:
        raise ValueError("Cannot generate embeddings for empty text.")

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings


if __name__ == "__main__":
    sample_texts = [
        "Ultrasonic testing uses high frequency sound waves.",
        "Radiographic testing uses X-rays to inspect materials.",
        "Ultrasonic inspection detects internal material defects."
    ]

    vectors = generate_embeddings(sample_texts)

    print("\nEmbedding test successful!")
    print("Number of sentences:", len(sample_texts))
    print("Embedding shape:", vectors.shape)
    print("First embedding dimensions:", vectors[0][:5])
