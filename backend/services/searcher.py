import os
import time
from typing import Any, Dict

from openai import AsyncOpenAI

from services.embedder import Embedder
from services.vectorstore import VectorStore


class Searcher:
    def __init__(self, vectorstore: VectorStore):
        self.vectorstore = vectorstore
        self.embedder = Embedder()
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def search(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        start = time.time()

        query_embedding = await self.embedder.embed(query)
        chunks = self.vectorstore.query(query_embedding, top_k)

        if not chunks:
            return {
                "answer": "Nothing found. Try indexing your notes folder first — hit the Re-index button and wait for it to finish.",
                "sources": [],
                "queryTimeMs": int((time.time() - start) * 1000),
            }

        context = "\n\n---\n\n".join(
            f"[Source: {c['metadata']['rel_path']}]\n{c['document']}"
            for c in chunks
        )

        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a personal knowledge assistant. Answer the user's question "
                        "using ONLY the context extracted from their notes. Be specific and direct. "
                        "Cite source file names inline when referencing specific content. "
                        "If the context is insufficient, say so clearly rather than speculating."
                    ),
                },
                {
                    "role": "user",
                    "content": f"Notes context:\n\n{context}\n\nQuestion: {query}",
                },
            ],
            temperature=0.2,
            max_tokens=1000,
        )

        answer = response.choices[0].message.content

        sources = [
            {
                "file": c["metadata"]["rel_path"],
                "excerpt": c["document"][:280] + ("…" if len(c["document"]) > 280 else ""),
                "relevanceScore": c["relevance_score"],
            }
            for c in chunks
        ]

        return {
            "answer": answer,
            "sources": sources,
            "queryTimeMs": int((time.time() - start) * 1000),
        }
