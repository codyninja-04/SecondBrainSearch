from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel, Field
from services.searcher import Searcher

router = APIRouter()


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=20)


@router.post("/search")
async def search(req: SearchRequest, request: Request):
    vectorstore = request.app.state.vectorstore
    searcher = Searcher(vectorstore)
    try:
        return await searcher.search(req.query, req.top_k)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
