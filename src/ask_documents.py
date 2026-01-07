import os
import json
from pathlib import Path

import pandas as pd
import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from src.vector_search import load_embeddings, search

BASE_DIR = Path(__file__).resolve().parents[1]
META_PATH = BASE_DIR / "outputs" / "documents_metadata_enriched.csv"
TEXT_PATH = BASE_DIR / "outputs" / "documents_text.jsonl"


load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)


def load_text_map():
    text_map = {}
    with TEXT_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            text_map[rec["document_id"]] = rec["text"]
    return text_map


def main():
    query = input("Ask your documents: ")

    # embed query
    q_emb = client.embeddings.create(
        model="text-embedding-3-large",
        input=query
    ).data[0].embedding

    q_emb = np.array(q_emb, dtype="float32")

    docs = load_embeddings()
    text_map = load_text_map()
    meta = pd.read_csv(META_PATH)

    top = search(q_emb, docs, top_k=5)

    context_blocks = []
    for score, doc in top:
        doc_id = doc["document_id"]
        text = text_map.get(doc_id, "")[:2000]
        context_blocks.append(f"[{doc_id}] Score: {score:.3f}\n{text}\n")

    full_context = "\n\n".join(context_blocks)

    response = client.chat.completions.create(

        model="gpt-4.1",
        messages=[

            {"role": "system", "content": "You are an O&M document assistant."},
            {"role": "user", "content": f"User query: {query}\n\nRelevant Docs:\n{full_context}"}
        ]
    )

    print("\n--- ANSWER ---\n")
    print(response.choices[0].message.content)
    print("\n--------------\n")


if __name__ == "__main__":

    main() 