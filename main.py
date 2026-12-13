import fitz  # PyMuPDF
from fastapi import FastAPI, UploadFile, HTTPException

app = FastAPI(title="AI Notes Assistant")

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/upload")
async def upload(file: UploadFile):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    data = await file.read()
    doc = fitz.open(stream=data, filetype="pdf")
    pages = [{"page": i + 1, "text": p.get_text()} for i, p in enumerate(doc)]
    if not any(p["text"].strip() for p in pages):
        raise HTTPException(422, "No text found. Is this a scanned PDF?")
    return {"filename": file.filename, "num_pages": len(pages), "pages": pages}