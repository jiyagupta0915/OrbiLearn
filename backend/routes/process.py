from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from utils.file_loader import extract_text
from llm.summarizer import summarize_text
from llm.quiz_generator import generate_quiz

router = APIRouter()

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    ext = file.filename.split(".")[-1].lower()
    try:
        if ext == "txt":
            text = await extract_text(file)
        elif ext == "pdf":
            file.file.seek(0)
            text = await extract_text(file)
        elif ext == "docx":
            file.file.seek(0)
            text = await extract_text(file)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")
        return {"text": text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/summarize")
async def summarize_file(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    ext = file.filename.split(".")[-1].lower()
    try:
        if ext == "txt":
            text = await extract_text(file)
        elif ext == "pdf":
            file.file.seek(0)
            text = await extract_text(file)
        elif ext == "docx":
            file.file.seek(0)
            text = await extract_text(file)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")
        
        summary = summarize_text(text)
        quiz = generate_quiz(text)

        return {"summary": summary, "quiz": quiz}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def extract_text_from_file(file: UploadFile) -> str:
    ext = file.filename.split(".")[-1].lower()
    if ext in ["txt", "pdf", "docx"]:
        file.file.seek(0)
        return await extract_text(file)
    else:
        raise ValueError("Unsupported file type")