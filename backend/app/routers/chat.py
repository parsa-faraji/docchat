from fastapi import APIRouter
from pydantic import BaseModel
import app.config
from app.rag.indexer import query_documents


router = APIRouter()

class QueryRequest(BaseModel):
    question: str

@router.post("/query")

async def query(request: QueryRequest):
    result = query_documents(request.question)
    return result

    