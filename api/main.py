import sys
import os
import json
import shutil
from pathlib import Path

import pandas as pd
import numpy as np
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from openai import AzureOpenAI  # Use Azure version
from mangum import Mangum

# Load Environment Variables
load_dotenv()

# --- AZURE OPENAI CONFIGURATION ---
# These pull from your .env (local) or Vercel Dashboard (production)
AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "https://suha-mf9ds212-eastus2.cognitiveservices.azure.com/")
AZURE_KEY = os.getenv("AZURE_OPENAI_API_KEY")
CHAT_DEPLOYMENT = os.getenv("DEPLOYMENT_NAME", "gpt-5-chat")
EMBED_DEPLOYMENT = os.getenv("EMBEDDING_DEPLOYMENT_NAME", "text-embedding-3-large")

# Initialize Azure Client
client = AzureOpenAI(
    azure_endpoint=AZURE_ENDPOINT,
    api_key=AZURE_KEY,
    api_version="2025-01-01-preview",
)

# Fix pathing so 'src' is visible to FastAPI
current_dir = Path(__file__).resolve().parent
root = current_dir.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

# Import vector search logic
from src.vector_search import load_embeddings, search

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- GLOBAL PATHS (Vercel Compatibility) ---
# On Vercel, the root is read-only. We must use /tmp for any file writes.
if os.environ.get("VERCEL"):
    INPUT_ROOT = Path("/tmp/data/Input_Documents")
    OUTPUT_DIR = Path("/tmp/outputs")
else:
    INPUT_ROOT = root / "data" / "Input_Documents" 
    OUTPUT_DIR = root / "outputs"

INPUT_ROOT.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

META_PATH = OUTPUT_DIR / "documents_metadata_enriched.csv"
TEXT_PATH = OUTPUT_DIR / "documents_text.jsonl"
ENRICHED_META = OUTPUT_DIR / "documents_metadata_enriched.csv"

def load_text_map():
    text_map = {}
    if not TEXT_PATH.exists():
        return text_map
    with TEXT_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            text_map[rec["document_id"]] = rec["text"]
    return text_map

@app.get("/files")
def get_files():
    if not META_PATH.exists():
        return []
    
    df = pd.read_csv(META_PATH)
    records = df.fillna("").to_dict(orient="records")
    
    for rec in records:
        file_id = rec.get("document_id")
        if file_id:
            file_path = INPUT_ROOT / file_id
            if file_path.exists():
                rec["size"] = f"{round(file_path.stat().st_size / 1024, 1)} KB"
                rec["date"] = pd.Timestamp(file_path.stat().st_mtime, unit='s').strftime("%Y-%m-%d")
            else:
                rec["size"] = "N/A"
    return records

@app.post("/ask")
async def ask_ai(data: dict):
    query = data.get("query")
    if not query: 
        return {"error": "No query provided"}

    try:
        all_files_data = get_files() 
        priority_file = None
        clean_query = query.lower()
        
        for f in all_files_data:
            fname = f['filename'].lower()
            if fname.replace(".pdf", "") in clean_query or clean_query in fname:
                priority_file = f
                break

        # Azure Embedding Call
        q_emb_resp = client.embeddings.create(
            model=EMBED_DEPLOYMENT,
            input=query
        )
        q_emb = np.array(q_emb_resp.data[0].embedding, dtype="float32")
        
        docs = load_embeddings()  
        text_map = load_text_map()
        top = search(q_emb, docs, top_k=15) 

        context_blocks = []
        if priority_file:
            context_blocks.append(
                f"PRIORITY_TARGET_FOUND: True\n"
                f"DISPLAY_NAME: {priority_file['filename']}\n"
                f"SYSTEM_PATH: {priority_file['document_id']}\n"
                f"TEXT: {text_map.get(priority_file['document_id'], '')[:1000]}"
            )

        for score, doc in top:
            doc_id = doc["document_id"]
            if priority_file and doc_id == priority_file['document_id']:
                continue
            filename = doc_id.split('/')[-1] if '/' in doc_id else doc_id
            context_blocks.append(
                f"DISPLAY_NAME: {filename}\n"
                f"SYSTEM_PATH: {doc_id}\n"
                f"TEXT: {text_map.get(doc_id, '')[:3000]}"
            )
        
        full_context = "\n\n".join(context_blocks)

        # Azure Chat Completion
        response = client.chat.completions.create(
            model=CHAT_DEPLOYMENT,
            messages=[
                {
                    "role": "system", 
                    "content": (
                        "You are a professional O&M Auditor. Always start with 'Sure! I've analyzed the files...'\n"
                        "STRICT RULES: Use exact DISPLAY_NAME. Format: Name | Status | Remark."
                    )
                },
                {"role": "user", "content": f"Query: {query}\n\nContext:\n{full_context}"}
            ],
            temperature=0.1
        )
        return {"answer": response.choices[0].message.content}

    except Exception as e:
        return {"error": str(e)}

@app.get("/portfolio")
def get_portfolio_assets():
    if not INPUT_ROOT.exists():
        return {"stats": {"properties": 0, "docs": 0}, "assets": []}

    assets = []
    total_docs = 0
    folders = [f for f in INPUT_ROOT.iterdir() if f.is_dir() and not f.name.startswith('.')]
    
    for idx, folder in enumerate(sorted(folders)):
        files = [f for f in folder.rglob("*") if f.is_file() and f.name != "metadata.json"]
        file_count = len(files)
        total_docs += file_count
        
        name = folder.name.replace("_", " ")
        img = "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab"
        
        meta_file = folder / "metadata.json"
        if meta_file.exists():
            with open(meta_file, "r") as f:
                meta = json.load(f)
                name = meta.get("name", name)
                img = meta.get("image", img)

        assets.append({
            "id": f"asset-{idx}",
            "folder_name": folder.name, 
            "name": name,
            "docs": file_count,
            "status": "active",
            "img": img
        })
    return {"stats": {"properties": len(assets), "docs": total_docs}, "assets": assets}

@app.get("/portfolio/{folder_name}/docs")
def get_folder_docs(folder_name: str):
    target_folder = INPUT_ROOT / folder_name
    if not target_folder.exists():
        return []

    db_df = pd.read_csv(ENRICHED_META).replace({np.nan: None}) if ENRICHED_META.exists() else pd.DataFrame()

    docs = []
    for file_path in target_folder.rglob("*"):
        if file_path.is_file() and not file_path.name.startswith('.') and file_path.name != "metadata.json":
            rel_path = str(file_path.relative_to(INPUT_ROOT)).replace(os.sep, "/")
            category, doc_type, asset_hint = "Uncategorized", "Document", ""
            
            if not db_df.empty:
                match = db_df[db_df['filename'] == file_path.name]
                if not match.empty:
                    category = match.iloc[0].get('system') or "Uncategorized"
                    doc_type = match.iloc[0].get('document_type') or "Document"
                    asset_hint = match.iloc[0].get('asset_hint') or ""

            docs.append({
                "id": rel_path,
                "name": file_path.name,
                "cat": str(category),
                "doc_type": str(doc_type),
                "asset_hint": str(asset_hint),
                "status": "Verified" if category != "Uncategorized" else "Processing",
                "date": pd.Timestamp(file_path.stat().st_mtime, unit='s').strftime("%Y-%m-%d"),
                "size": f"{round(file_path.stat().st_size / 1024, 1)} KB",
                "user": "System"
            })
    return docs

@app.post("/classify-document")
async def classify_document(file: UploadFile = File(...), folder_name: str = Form(...)):
    try:
        target_dir = INPUT_ROOT / folder_name
        target_dir.mkdir(parents=True, exist_ok=True)
        save_path = target_dir / file.filename
        
        with save_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        response = client.chat.completions.create(
            model=CHAT_DEPLOYMENT,
            messages=[{"role": "system", "content": "Return ONLY the category name: HVAC, Electrical, Fire, or Plumbing."},
                      {"role": "user", "content": f"Classify: {file.filename}"}],
            temperature=0
        )
        category = response.choices[0].message.content.strip().replace(".", "")
        return {"document_id": f"{folder_name}/{file.filename}", "category": category, "name": file.filename, "status": "Verified"}
    except Exception as e:
        return {"error": str(e)}, 500

@app.get("/preview/{document_id:path}")
async def preview_document(document_id: str):
    file_path = INPUT_ROOT / document_id
    if not file_path.exists():
        return {"error": "File not found"}, 404
    return FileResponse(path=file_path)

@app.post("/create-asset")
async def create_asset(data: dict):
    asset_name = data.get("name")
    if not asset_name: return {"error": "Name required"}, 400
    folder_name = asset_name.replace(" ", "_")
    target_dir = INPUT_ROOT / folder_name
    target_dir.mkdir(parents=True, exist_ok=True)
    with open(target_dir / "metadata.json", "w") as f:
        json.dump({"name": asset_name, "image": data.get("image", "")}, f)
    return {"status": "success", "folder_name": folder_name}

@app.delete("/portfolio/{folder_name}/docs/{filename}")
async def delete_document(folder_name: str, filename: str):
    file_path = INPUT_ROOT / folder_name / filename
    if file_path.exists():
        file_path.unlink()
        return {"status": "success"}
    return {"error": "Not found"}, 404

@app.delete("/portfolio/assets/{folder_name}")
async def delete_asset_folder(folder_name: str):
    folder_path = INPUT_ROOT / folder_name
    if folder_path.exists():
        shutil.rmtree(folder_path)
        return {"status": "success"}
    return {"error": "Not found"}, 404

@app.patch("/portfolio/assets/{folder_name}")
async def update_asset_metadata(folder_name: str, data: dict):
    meta_file = INPUT_ROOT / folder_name / "metadata.json"
    if not meta_file.parent.exists(): return {"error": "Not found"}, 404
    metadata = json.load(open(meta_file)) if meta_file.exists() else {}
    metadata.update({k: v for k, v in data.items() if k in ["name", "image"]})
    json.dump(metadata, open(meta_file, "w"))
    return {"status": "success"}

# --- VERCEL HANDLER ---
handler = Mangum(app)