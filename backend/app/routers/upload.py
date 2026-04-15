#here we add the code for uploading files to the server
from fastapi import APIRouter, File, UploadFile
import os
import app.config
from app.rag.indexer import index_document

router = APIRouter()
@router.post("/upload")

async def upload_file(file: UploadFile = File(...)):
    os.makedirs("files", exist_ok=True)

    file_location= f"files/{file.filename}"
    content = await file.read()
    with open(file_location, "wb") as f:
        f.write(content)
    
    # index the document using the logic from indexer.py
    text = content.decode("utf-8")
    result = index_document(text, doc_id=file.filename)

    return {
        "info": f"File '{file.filename}' uploaded and indexed successfully.",
        "chunks": result["chunks"]
    }




