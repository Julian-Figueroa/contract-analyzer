#!/usr/bin/env python3
"""
Run contract analysis on a local PDF and print the structured result.

Usage:
    python scripts/test_analysis.py path/to/contract.pdf
"""
import io
import json
import sys
import time

from pypdf import PdfReader

sys.path.insert(0, ".")
from app.services.contract_analyzer import analyze_contract


def extract_text(path: str) -> str:
    with open(path, "rb") as f:
        reader = PdfReader(io.BytesIO(f.read()))
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n\n".join(pages).strip()
    if not text:
        print("Warning: no text extracted — PDF may be scanned.")
    return text


def main():
    if len(sys.argv) != 2:
        print("Usage: python scripts/test_analysis.py path/to/contract.pdf")
        sys.exit(1)

    pdf_path = sys.argv[1]
    print(f"Extracting text from {pdf_path}...")
    text = extract_text(pdf_path)
    print(f"Extracted {len(text)} characters across {text.count(chr(12)) + 1} pages.\n")

    print("Analyzing contract...")
    start = time.time()
    result = analyze_contract(text)
    elapsed = time.time() - start

    print(f"Analysis completed in {elapsed:.1f}s\n")
    print(json.dumps(result.model_dump(), indent=2))


if __name__ == "__main__":
    main()
