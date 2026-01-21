from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from pathlib import Path
import json
import PyPDF2
import numpy as np
import uvicorn
import os
import google.generativeai as genai


genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

EMBED_MODEL = "models/text-embedding-004"
GEN_MODEL = "gemini-flash-latest"
# GEN_MODEL = "gemini-2.0-flash"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STORAGE_DIR = Path("./vector_storage")
STORAGE_DIR.mkdir(exist_ok=True)
VECTORS_FILE = STORAGE_DIR / "vectors.json"



class UploadResponse(BaseModel):
    filename: str
    status: str
    chunks: int

class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    sources: list | None = None



def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for i, page in enumerate(reader.pages):
            text += f"\n[Page {i+1}]\n"
            text += page.extract_text() or ""
    return text


def chunk_text(text, chunk_size=1000, overlap=200):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


def embed(text: str):
    result = genai.embed_content(
        model=EMBED_MODEL,
        content=text
    )
    return result["embedding"]


def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def save_vectors(chunks, embeddings):
    data = []
    for i, (c, e) in enumerate(zip(chunks, embeddings)):
        data.append({
            "id": i,
            "text": c,
            "embedding": e,
        })

    with open(VECTORS_FILE, "w") as f:
        json.dump(data, f)


def load_vectors():
    if VECTORS_FILE.exists():
        with open(VECTORS_FILE) as f:
            return json.load(f)
    return []



@app.post("/api/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    try:
        if not file.filename.endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files allowed")

        file_path = STORAGE_DIR / file.filename

        with open(file_path, "wb") as f:
            f.write(await file.read())

        text = extract_text_from_pdf(str(file_path))
        chunks = chunk_text(text)

        embeddings = [embed(c) for c in chunks]

        save_vectors(chunks, embeddings)

        return UploadResponse(
            filename=file.filename,
            status="success",
            chunks=len(chunks)
        )

    except Exception as e:
        print("Upload error:", e)
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        vectors = load_vectors()

        if not vectors:
            raise HTTPException(status_code=400, detail="No PDF uploaded")

        query_emb = embed(request.question)

        scored = []
        for v in vectors:
            sim = cosine(np.array(query_emb), np.array(v["embedding"]))
            scored.append({
                "text": v["text"],
                "similarity": sim
            })

        scored.sort(key=lambda x: x["similarity"], reverse=True)
        top_chunks = scored[:4]

        context = "\n\n".join(c["text"] for c in top_chunks)

        model = genai.GenerativeModel(model_name=GEN_MODEL)

        prompt = f"""
You are a medical insurance assistant.
Answer ONLY from the policy text.

Policy Context:
{context}

Question:
{request.question}
"""

        response = model.generate_content(prompt)

        return ChatResponse(
            answer=response.text,
            sources=[{"similarity": c["similarity"]} for c in top_chunks]
        )

    except Exception as e:
        print("Chat error:", e)
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.get("/api/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("main:app", port=8000, reload=True)


# # cached
# from fastapi import FastAPI, File, UploadFile, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse
# from pydantic import BaseModel
# from pathlib import Path
# import json
# import PyPDF2
# import numpy as np
# import uvicorn
# import os
# import hashlib
# import google.generativeai as genai

# # ---------------- CONFIG ----------------

# genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# EMBED_MODEL = "models/text-embedding-004"
# GEN_MODEL = "gemini-flash-latest"

# app = FastAPI()

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:3000"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# STORAGE_DIR = Path("./vector_storage")
# STORAGE_DIR.mkdir(exist_ok=True)

# # store vectors per pdf hash
# INDEX_DIR = STORAGE_DIR / "indices"
# INDEX_DIR.mkdir(exist_ok=True)


# # ---------------- MODELS ----------------

# class UploadResponse(BaseModel):
#     filename: str
#     status: str
#     chunks: int

# class ChatRequest(BaseModel):
#     question: str

# class ChatResponse(BaseModel):
#     answer: str
#     sources: list | None = None


# # ---------------- HELPERS ----------------

# def extract_text_from_pdf(file_path: str) -> str:
#     text = ""
#     with open(file_path, "rb") as f:
#         reader = PyPDF2.PdfReader(f)
#         for i, page in enumerate(reader.pages):
#             text += f"\n[Page {i+1}]\n"
#             text += page.extract_text() or ""
#     return text


# def chunk_text(text, chunk_size=1200, overlap=150):
#     chunks = []
#     start = 0
#     while start < len(text):
#         end = start + chunk_size
#         chunks.append(text[start:end])
#         start = end - overlap
#     return chunks


# def embed(text: str):
#     result = genai.embed_content(
#         model=EMBED_MODEL,
#         content=text
#     )
#     return result["embedding"]


# def cosine(a, b):
#     return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


# def file_hash(path: Path):
#     h = hashlib.md5()
#     with open(path, "rb") as f:
#         h.update(f.read())
#     return h.hexdigest()


# def save_vectors(pdf_hash, chunks, embeddings):
#     data = []
#     for i, (c, e) in enumerate(zip(chunks, embeddings)):
#         data.append({
#             "id": i,
#             "text": c,
#             "embedding": e,
#         })

#     with open(INDEX_DIR / f"{pdf_hash}.json", "w") as f:
#         json.dump(data, f)


# def load_vectors(pdf_hash):
#     file = INDEX_DIR / f"{pdf_hash}.json"
#     if file.exists():
#         with open(file) as f:
#             return json.load(f)
#     return []


# # ---------------- API ----------------

# @app.post("/api/upload", response_model=UploadResponse)
# async def upload_pdf(file: UploadFile = File(...)):
#     try:
#         if not file.filename.endswith(".pdf"):
#             raise HTTPException(status_code=400, detail="Only PDF files allowed")

#         file_path = STORAGE_DIR / file.filename

#         with open(file_path, "wb") as f:
#             f.write(await file.read())

#         pdf_hash = file_hash(file_path)

#         # ✅ Cache hit: already embedded
#         cached_vectors = load_vectors(pdf_hash)
#         if cached_vectors:
#             return UploadResponse(
#                 filename=file.filename,
#                 status="already indexed (cache hit)",
#                 chunks=len(cached_vectors)
#             )

#         # Otherwise embed
#         text = extract_text_from_pdf(str(file_path))
#         chunks = chunk_text(text)

#         embeddings = [embed(c) for c in chunks]

#         save_vectors(pdf_hash, chunks, embeddings)

#         return UploadResponse(
#             filename=file.filename,
#             status="indexed",
#             chunks=len(chunks)
#         )

#     except Exception as e:
#         print("Upload error:", e)
#         return JSONResponse(status_code=500, content={"error": str(e)})


# @app.post("/api/chat", response_model=ChatResponse)
# async def chat(request: ChatRequest):
#     try:
#         # load latest uploaded pdf
#         index_files = list(INDEX_DIR.glob("*.json"))
#         if not index_files:
#             raise HTTPException(status_code=400, detail="No PDF uploaded")

#         latest_index = max(index_files, key=os.path.getctime)
#         vectors = json.load(open(latest_index))

#         query_emb = embed(request.question)

#         scored = []
#         for v in vectors:
#             sim = cosine(np.array(query_emb), np.array(v["embedding"]))
#             scored.append({
#                 "text": v["text"],
#                 "similarity": sim
#             })

#         scored.sort(key=lambda x: x["similarity"], reverse=True)
#         top_chunks = scored[:3]

#         context = "\n\n".join(c["text"] for c in top_chunks)

#         model = genai.GenerativeModel(model_name=GEN_MODEL)

#         prompt = f"""
# You are a medical insurance assistant.
# Answer ONLY from the policy text.

# Policy Context:
# {context}

# Question:
# {request.question}
# """

#         response = model.generate_content(prompt)

#         return ChatResponse(
#             answer=response.text,
#             sources=[{"similarity": c["similarity"]} for c in top_chunks]
#         )

#     except Exception as e:
#         print("Chat error:", e)
#         return JSONResponse(status_code=500, content={"error": str(e)})


# @app.get("/api/health")
# def health():
#     return {"status": "ok"}


# if __name__ == "__main__":
#     uvicorn.run("main:app", port=8000, reload=True)
