import os
import asyncio
from fastapi import APIRouter, Request

router = APIRouter()


@router.post("/index")
async def trigger_index(request: Request):
    indexer = request.app.state.indexer
    notes_dir = os.getenv("NOTES_DIR", "./sample_notes")
    asyncio.create_task(indexer.index_directory(notes_dir))
    return {"message": "Indexing started", "directory": notes_dir}


@router.get("/index/status")
async def index_status(request: Request):
    indexer = request.app.state.indexer
    vectorstore = request.app.state.vectorstore
    watcher = request.app.state.watcher

    stats = vectorstore.get_stats()
    return {
        "totalFiles": stats["total_files"],
        "totalChunks": stats["total_chunks"],
        "lastIndexed": indexer.last_indexed,
        "watcherActive": watcher.is_running(),
        "isIndexing": indexer.is_indexing,
    }
