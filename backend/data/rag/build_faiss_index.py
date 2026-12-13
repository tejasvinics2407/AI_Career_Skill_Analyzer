
import numpy as np
import faiss
from pathlib import Path

BASE_DIR = Path(__file__).parent
VECTOR_DIR = BASE_DIR / "vector_store"

EMBEDDINGS_PATH = VECTOR_DIR / "job_embeddings.npy"
INDEX_PATH = VECTOR_DIR / "job_index.faiss"


def main():
    embeddings = np.load(EMBEDDINGS_PATH).astype("float32")

    dimension = embeddings.shape[1]

    # Inner product on normalized vectors = cosine similarity
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    faiss.write_index(index, str(INDEX_PATH))

    print("\n--- FAISS INDEX SUMMARY ---")
    print("Total vectors indexed:", index.ntotal)
    print("Vector dimensions:", dimension)
    print("Index type: IndexFlatIP")
    print("Saved index to:", INDEX_PATH)


if __name__ == "__main__":
    main()
