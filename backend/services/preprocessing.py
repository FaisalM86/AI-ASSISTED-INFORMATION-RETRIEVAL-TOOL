import re
from typing import List, Dict, Any
import uuid

# Norwegian ordinals mapping for query normalization
NORWEGIAN_ORDINALS = {
    "første": "1.",
    "andre": "2.",
    "tredje": "3.",
    "fjerde": "4.",
    "femte": "5.",
    "sjette": "6.",
    "syvende": "7.",
    "åttende": "8.",
    "niende": "9.",
    "tiende": "10."
}

# Roman numerals mapping
ROMAN_NUMERALS = {
    "i": "1",
    "ii": "2",
    "iii": "3",
    "iv": "4",
    "v": "5",
    "vi": "6",
    "vii": "7",
    "viii": "8",
    "ix": "9",
    "x": "10"
}

# Norwegian text normalization and paragraph segmentation for legal documents

def normalize_text(text: str) -> str:
    """
    Normalize Norwegian text: lowercase, strip, normalize whitespace, standardize punctuation.
    """
    text = text.lower()
    text = re.sub(r"[\u2013\u2014]", "-", text)  # normalize dashes
    text = re.sub(r"[\u00A0\t\r\f]", " ", text)  # normalize whitespace
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    return text


def segment_paragraphs(text: str, document_id: int) -> List[Dict[str, Any]]:
    """
    Segment text into paragraphs, detect legal structure (§, ledd, etc.), and extract metadata.
    Returns a list of dicts with: section_reference, document_id, paragraph_id, text
    """
    # Regex for Norwegian legal sections: § 1, § 2-3, § 4 første ledd, etc.
    section_pattern = re.compile(r"(§\s*\d+[a-zA-Z\-\d]*)([^§]*)", re.MULTILINE)
    segments = []
    for match in section_pattern.finditer(text):
        section_ref = match.group(1).strip()
        section_text = match.group(2).strip()
        # Further split by ledd (subsections)
        ledd_pattern = re.compile(r"(\d+\.\s*ledd)(.*?)(?=\d+\.\s*ledd|$)", re.DOTALL)
        ledd_matches = list(ledd_pattern.finditer(section_text))
        if ledd_matches:
            for ledd_match in ledd_matches:
                ledd_ref = ledd_match.group(1).strip()
                para_text = ledd_match.group(2).strip()
                paragraph_id = str(uuid.uuid4())
                segments.append({
                    "section_reference": f"{section_ref} {ledd_ref}",
                    "document_id": document_id,
                    "paragraph_id": paragraph_id,
                    "text": para_text
                })
        else:
            # No ledd, treat the whole section as one paragraph
            paragraph_id = str(uuid.uuid4())
            segments.append({
                "section_reference": section_ref,
                "document_id": document_id,
                "paragraph_id": paragraph_id,
                "text": section_text
            })
    return segments


def preprocess_document(text: str, document_id: int) -> List[Dict[str, Any]]:
    """
    Full preprocessing pipeline: normalize and segment.
    """
    norm = normalize_text(text)
    return segment_paragraphs(norm, document_id)


def normalize_text_light(text: str) -> str:
    """
    Light normalization for query text: preserves more structure than full normalization.
    """
    text = re.sub(r"[\u2013\u2014]", "-", text)  # normalize dashes
    text = re.sub(r"[\u00A0\t\r\f]", " ", text)  # normalize whitespace
    text = re.sub(r"\s+", " ", text)  # collapse multiple spaces
    text = text.strip()
    return text


def normalize_norwegian_legal_query(query: str) -> str:
    """
    Normalize Norwegian legal queries: convert ordinals, Roman numerals, and standardize section references.
    """
    # Convert Norwegian ordinal words to numeric form
    for word, numeric in NORWEGIAN_ORDINALS.items():
        # Match whole words only
        query = re.sub(rf'\b{word}\b', numeric, query, flags=re.IGNORECASE)
    
    # Convert Roman numerals (case-insensitive, word boundaries)
    for roman, numeric in ROMAN_NUMERALS.items():
        query = re.sub(rf'\b{roman}\b', numeric, query, flags=re.IGNORECASE)
    
    # Standardize section references (§)
    query = re.sub(r'paragraf\s+(\d+)', r'§ \1', query, flags=re.IGNORECASE)
    query = re.sub(r'§\s*(\d+)', r'§ \1', query)  # normalize spacing after §
    
    return query
