import os
from typing import Any, Dict, List
import chromadb


class VectorStore:
    def __init__(self):
        chroma_dir = os.getenv("CHROMA_DIR", "./chroma_db")
        os.makedirs(chroma_dir, exist_ok=True)

        self.client = chromadb.PersistentClient(path=chroma_dir)
        self.collection = self.client.get_or_create_collection(
            name="second_brain",
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(
        self,
        file_path: str,
        rel_path: str,
        chunks: List[str],
        embeddings: List[List[float]],
    ):
        if not chunks:
            return

        ids = [f"{file_path}::{i}" for i in range(len(chunks))]
        metadatas = [
            {"file_path": file_path, "rel_path": rel_path, "chunk_index": i}
            for i in range(len(chunks))
        ]
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=chunks,
            metadatas=metadatas,
        )

    def query(
        self, embedding: List[float], top_k: int = 5
    ) -> List[Dict[str, Any]]:
        count = self.collection.count()
        if count == 0:
            return []

        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=min(top_k, count),
            include=["documents", "metadatas", "distances"],
        )

        output = []
        for i, _ in enumerate(results["ids"][0]):
            distance = results["distances"][0][i]
            output.append(
                {
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "relevance_score": round(max(0.0, 1 - distance), 4),
                }
            )
        return output

    def delete_file(self, file_path: str):
        try:
            existing = self.collection.get(where={"file_path": file_path})
            if existing["ids"]:
                self.collection.delete(ids=existing["ids"])
        except Exception:
            pass

    def get_stats(self) -> Dict[str, Any]:
        try:
            count = self.collection.count()
            if count == 0:
                return {"total_files": 0, "total_chunks": 0}
            all_meta = self.collection.get(include=["metadatas"])
            unique_files = {m["file_path"] for m in all_meta["metadatas"]}
            return {"total_files": len(unique_files), "total_chunks": count}
        except Exception:
            return {"total_files": 0, "total_chunks": 0}
