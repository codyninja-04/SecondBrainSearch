import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from routes import search, index
from services.indexer import Indexer
from services.vectorstore import VectorStore
from services.watcher import Watcher


@asynccontextmanager
async def lifespan(app: FastAPI):
    notes_dir = os.getenv("NOTES_DIR", "./sample_notes")
    vectorstore = VectorStore()
    indexer = Indexer(vectorstore)

    app.state.vectorstore = vectorstore
    app.state.indexer = indexer

    if os.path.isdir(notes_dir):
        asyncio.create_task(indexer.index_directory(notes_dir))

    watcher = Watcher(notes_dir, indexer)
    watcher.start()
    app.state.watcher = watcher

    yield

    watcher.stop()


app = FastAPI(title="Second Brain Search API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router)
app.include_router(index.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "Second Brain Search"}
