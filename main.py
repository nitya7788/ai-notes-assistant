import pymupdf
from fastapi import FastAPI, UploadFile, HTTPException
from db import init_db, SessionLocal, User, Document, Chunk

init_db()
app = FastAPI(title="AI Notes Assistant")

TEST_USER_ID = 1  # temporary: real users come on Day 5

def ensure_test_user(db):
    if not db.get(User, TEST_USER_ID):
        db.add(User(id=TEST_USER_ID, email="test@example.com", password_hash="x"))
        db.commit()

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/upload")
async def upload(file: UploadFile):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    data = await file.read()
    try:
        pdf = pymupdf.open(stream=data, filetype="pdf")
    except Exception:
        raise HTTPException(400, "Could not read this PDF")

    pages = [(i + 1, p.get_text()) for i, p in enumerate(pdf)]
    pages = [(n, t) for n, t in pages if t.strip()]
    if not pages:
        raise HTTPException(422, "No text found. Is this a scanned PDF?")

    with SessionLocal() as db:
        ensure_test_user(db)
        doc = Document(user_id=TEST_USER_ID, filename=file.filename)
        doc.chunks = [Chunk(user_id=TEST_USER_ID, page=n, text=t) for n, t in pages]
        db.add(doc)
        db.commit()
        return {"document_id": doc.id, "filename": doc.filename, "pages_saved": len(pages)}

@app.get("/documents")
def list_documents():
    with SessionLocal() as db:
        docs = db.query(Document).filter(Document.user_id == TEST_USER_ID).all()
        return [{"id": d.id, "filename": d.filename, "created_at": d.created_at} for d in docs]

@app.get("/documents/{doc_id}/pages")
def get_pages(doc_id: int):
    with SessionLocal() as db:
        doc = db.get(Document, doc_id)
        if not doc or doc.user_id != TEST_USER_ID:
            raise HTTPException(404, "Document not found")
        return [{"page": c.page, "text": c.text} for c in sorted(doc.chunks, key=lambda c: c.page)]

@app.delete("/documents/{doc_id}")
def delete_document(doc_id: int):
    with SessionLocal() as db:
        doc = db.get(Document, doc_id)
        if not doc or doc.user_id != TEST_USER_ID:
            raise HTTPException(404, "Document not found")
        db.delete(doc)
        db.commit()
        return {"deleted": doc_id}