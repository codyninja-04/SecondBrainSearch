import os
from datetime import datetime, timezone
from typing import Optional

from parsers.markdown_parser import MarkdownParser
from parsers.pdf_parser import PDFParser
from parsers.text_parser import TextParser
from services.embedder import Embedder
from services.vectorstore import VectorStore

SUPPORTED = {".md", ".mdx", ".pdf", ".txt"}
MAX_FILE_BYTES = 10 * 1024 * 1024


class Indexer:
    def __init__(self, vectorstore: VectorStore):
        self.vectorstore = vectorstore
        self.embedder = Embedder()
        self.last_indexed: Optional[str] = None
        self.is_indexing = False

        self._parsers = {
            ".md": MarkdownParser(),
            ".mdx": MarkdownParser(),
            ".pdf": PDFParser(),
            ".txt": TextParser(),
        }

    async def index_directory(self, directory: str):
        if self.is_indexing:
            return
        self.is_indexing = True
        try:
            for file_path in self._discover(directory):
                await self.index_file(file_path, base_dir=directory)
            self.last_indexed = datetime.now(timezone.utc).isoformat()
        finally:
            self.is_indexing = False

    async def index_file(self, file_path: str, base_dir: str = ""):
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in SUPPORTED:
            return

        try:
            if os.path.getsize(file_path) > MAX_FILE_BYTES:
                print(f"[WARN] Skipping oversized file: {file_path}")
                return
        except OSError:
            return

        parser = self._parsers.get(ext)
        if not parser:
            return

        text = parser.parse(file_path)
        if not text:
            return

        chunks = self._chunk(text)
        if not chunks:
            return

        self.vectorstore.delete_file(file_path)
        embeddings = await self.embedder.embed_batch(chunks)
        rel = os.path.relpath(file_path, base_dir) if base_dir else file_path
        self.vectorstore.add_chunks(file_path, rel, chunks, embeddings)

    def remove_file(self, file_path: str):
        self.vectorstore.delete_file(file_path)

    def _discover(self, directory: str):
        files = []
        for root, dirs, names in os.walk(directory):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for name in names:
                if os.path.splitext(name)[1].lower() in SUPPORTED:
                    full = os.path.join(root, name)
                    if os.path.isfile(full):
                        files.append(full)
        return files

    def _chunk(self, text: str) -> list[str]:
        size = int(os.getenv("CHUNK_SIZE", 500))
        overlap = int(os.getenv("CHUNK_OVERLAP", 50))
        words = text.split()
        if not words:
            return []

        chunks, start = [], 0
        while start < len(words):
            chunk = " ".join(words[start : start + size])
            if chunk.strip():
                chunks.append(chunk)
            start += size - overlap
        return chunks
