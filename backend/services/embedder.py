import asyncio
import os
from typing import List
from openai import AsyncOpenAI


class Embedder:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = "text-embedding-3-small"

    async def embed(self, text: str) -> List[float]:
        resp = await self.client.embeddings.create(model=self.model, input=text)
        return resp.data[0].embedding

    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        batch_size = 100
        all_embeddings: List[List[float]] = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i : i + batch_size]
            attempt = 0
            while True:
                try:
                    resp = await self.client.embeddings.create(
                        model=self.model, input=batch
                    )
                    all_embeddings.extend(d.embedding for d in resp.data)
                    break
                except Exception as e:
                    if "rate" in str(e).lower() and attempt < 5:
                        await asyncio.sleep(2 ** attempt)
                        attempt += 1
                    else:
                        raise

        return all_embeddings
