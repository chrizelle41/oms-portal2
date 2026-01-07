from fastapi import FastAPI
from pydantic import BaseModel
import json
import numpy as np
from openai import OpenAI
from vector_search import load_embeddings, search
import pandas as pd
from pathlib import Path

app = FastAPI()

BASE_DIR = Path(__file__).parent
META_PATH = BASE_DIR / "outputs/documents_metadata_enriched.csv"
TEXT_PATH = BASE_DIR / "outputs/documents_text.jsonl"

client = OpenAI(api_key="YOUR_API_KEY")  # or from env

# Load embeddings & metadata once
docs = load_embeddings()
meta = pd.read_csv(META_PATH)
with open(TEXT_PATH, "r", encoding="utf-8") as f:
    text_map = {json.loads(line)["document_id"]: json.loads(line)["text"] for line in f}

class Query(BaseModel):
    prompt: str

@app.post("/ask")
def ask_ai(query: Query):
    # Embed query
    q_emb = np.array(client.embeddings.create(
        model="text-embedding-3-large",
        input=query.prompt
    ).data[0].embedding, dtype="float32")

    results = search(q_emb, docs, top_k=3)
    context = "\n".join([text_map.get(r[1]["document_id"], "")[:1500] for r in results])

    response = client.chat.completions.create(
        model="gpt-4.1",
        messages=[
            {"role": "system", "content": "You are a helpful O&M assistant."},
            {"role": "user", "content": f"Context: {context}\n\nQuestion: {query.prompt}"}
        ]
    )
    return {"answer": response.choices[0].message.content}
