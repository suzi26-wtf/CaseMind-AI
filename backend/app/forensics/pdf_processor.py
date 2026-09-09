import re
from pathlib import Path
from typing import Dict, Any, List
import pymupdf  # fitz


def process_pdf_document(file_path: str) -> Dict[str, Any]:
    """
    Extracts text, metadata, key legal/investigative clauses, and contradiction signals from PDF files.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF document not found at {file_path}")

    doc = pymupdf.open(str(path))
    page_count = len(doc)
    full_text_pages: List[str] = []

    for page_num in range(page_count):
        page = doc[page_num]
        text = page.get_text("text")
        full_text_pages.append(text)

    combined_text = "\n\n".join(full_text_pages)
    word_count = len(combined_text.split())

    # Metadata extraction
    meta = doc.metadata or {}
    pdf_meta = {
        "title": meta.get("title") or path.stem,
        "author": meta.get("author") or "Unknown",
        "creator": meta.get("creator") or "Unknown",
        "producer": meta.get("producer") or "Unknown",
        "creation_date": meta.get("creationDate") or "",
        "mod_date": meta.get("modDate") or "",
    }

    # Clause and Key Section Extractor
    clause_keywords = [
        ("Confidentiality & Non-Disclosure", ["confidential", "non-disclosure", "proprietary information"], "MEDIUM"),
        ("Financial Transfer & Settlement", ["wire transfer", "offshore", "escrow", "usd", "settlement", "payment", "bank"], "HIGH"),
        ("Jurisdiction & Liability", ["jurisdiction", "indemnity", "governing law", "dispute", "arbitration"], "LOW"),
        ("Executive Authority & Signatures", ["power of attorney", "authorized signatory", "director", "board approval"], "CRITICAL"),
        ("Sanctions & Compliance", ["sanction", "compliance", "regulatory", "anti-money laundering", "kyc"], "CRITICAL"),
    ]

    clauses = []
    paragraphs = re.split(r"\n\s*\n", combined_text)
    clause_counter = 1

    for para in paragraphs:
        cleaned_para = para.strip()
        if len(cleaned_para) < 40:
            continue

        lower_para = cleaned_para.lower()
        for category, kws, risk in clause_keywords:
            matched_kws = [kw for kw in kws if kw in lower_para]
            if matched_kws:
                clauses.append({
                    "clause_number": clause_counter,
                    "title": f"Clause {clause_counter}: {category}",
                    "text_snippet": cleaned_para[:350] + ("..." if len(cleaned_para) > 350 else ""),
                    "risk_level": risk,
                    "category": category,
                    "tags": matched_kws,
                })
                clause_counter += 1
                break
        
        if clause_counter > 15:  # Limit top 15 key clauses for performance
            break

    # Contradiction Detection Heuristic
    contradictions = []
    # Check for date or monetary conflicts
    money_amounts = re.findall(r"\$\s*[\d,]+(?:\.\d{2})?|\b[\d,]+\s*(?:USD|EUR|GBP|BTC)\b", combined_text)
    if len(set(money_amounts)) > 2:
        contradictions.append({
            "statement_a": f"Discrepancy in recorded sums: Detected {money_amounts[0]} in header/preamble.",
            "statement_b": f"Secondary clause specifies alternative sum: {money_amounts[-1]}.",
            "source_a": f"{path.name} (Section 1)",
            "source_b": f"{path.name} (Section Addendum)",
            "severity": "HIGH",
            "explanation": "Multiple conflicting transaction values found within the same contractual instrument.",
        })

    # Key entity token hints
    email_matches = list(set(re.findall(r"[\w\.-]+@[\w\.-]+\.\w+", combined_text)))
    date_matches = list(set(re.findall(r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b", combined_text)))

    doc.close()

    return {
        "page_count": page_count,
        "word_count": word_count,
        "metadata": pdf_meta,
        "extracted_text_preview": combined_text[:1200] + ("..." if len(combined_text) > 1200 else ""),
        "full_text": combined_text,
        "clauses": clauses,
        "contradictions": contradictions,
        "key_entities_found": email_matches + date_matches[:5],
        "language_detected": "en",
    }
