import os
import json
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
from tqdm import tqdm

BASE_DIR = Path(__file__).resolve().parents[1]
META_PATH = BASE_DIR / "outputs" / "documents_metadata.csv"
TEXT_PATH = BASE_DIR / "outputs" / "documents_text.jsonl"
OUTPUT_PATH = BASE_DIR / "outputs" / "documents_metadata_enriched.csv"

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key else None


def load_text_index():
    """Return dict: document_id -> text (shortened)."""
    text_map = {}
    if not TEXT_PATH.exists():
        return text_map

    with TEXT_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            text_map[rec["document_id"]] = rec["text"][:4000]  
    return text_map


def classify_doc(filename: str, building: str, text_sample: str) -> dict:
    """
    Call AI to guess system, document_type, asset_hint.
    If no API key, return blanks.
    """
    if client is None:
        return {"system": "", "document_type": "", "asset_hint": ""}

    prompt = f"""
You are helping organise building O&M documentation.

Given this info, classify the document.

Building: {building}
Filename: {filename}

Short content sample:
{text_sample[:3000]}

Return a concise JSON object with:
- system: one of [HVAC, Electrical, Fire, Plumbing, Lifts, Security, General, Other]
- document_type: e.g. Manual, Warranty, Certificate, Commissioning Report, Test Report, Schedule, Spec, Drawing, Other
- asset_hint: short free text like "AHU-3", "Chiller", "Lighting", or "" if unclear.
"""

    resp = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0
    )
    data = json.loads(resp.choices[0].message.content)
    # Ensure keys exist
    return {
        "system": data.get("system", ""),
        "document_type": data.get("document_type", ""),
        "asset_hint": data.get("asset_hint", "")
    }


def main():
    if not META_PATH.exists():
        raise SystemExit(f"Metadata CSV not found: {META_PATH}")

    df = pd.read_csv(META_PATH)
    text_map = load_text_index()

    systems = []
    doc_types = []
    asset_hints = []

    for _, row in tqdm(df.iterrows(), total=len(df), desc="Enriching metadata"):
        doc_id = row["document_id"]
        text_sample = text_map.get(doc_id, "")

        result = classify_doc(
            filename=row["filename"],
            building=row["building"],
            text_sample=text_sample
        )

        systems.append(result["system"])
        doc_types.append(result["document_type"])
        asset_hints.append(result["asset_hint"])

    df["system"] = systems
    df["document_type"] = doc_types
    df["asset_hint"] = asset_hints

    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Saved enriched metadata to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()