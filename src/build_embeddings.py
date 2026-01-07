import os
import json
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
from tqdm import tqdm

BASE_DIR = Path(__file__).resolve().parents[1]
TEXT_PATH = BASE_DIR / "outputs" / "documents_text.jsonl"
EMBED_PATH = BASE_DIR / "outputs" / "document_embeddings.jsonl"

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)


def main():
    if not TEXT_PATH.exists():
        raise SystemExit(f"Text file not found: {TEXT_PATH}")

    with TEXT_PATH.open("r", encoding="utf-8") as f:
        lines = [json.loads(l) for l in f]

    with EMBED_PATH.open("w", encoding="utf-8") as out:
        for rec in tqdm(lines, desc="Embedding documents"):
            text = rec["text"][:8000]  # max for embedding
            doc_id = rec["document_id"]

            emb = client.embeddings.create(
                model="text-embedding-3-large",
                input=text
            )

            out.write(json.dumps({
                "document_id": doc_id,
                "embedding": emb.data[0].embedding
            }) + "\n")

    print(f"Saved embeddings to {EMBED_PATH}")


if __name__ == "__main__":
    main()