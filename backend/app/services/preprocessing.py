import re
from typing import List, Dict, Any
import uuid

# Norwegian text normalization and paragraph segmentation for legal documents

# Mapping of Norwegian ordinal words to numbers (for document segmentation)
NORWEGIAN_ORDINALS = {
    "første": "1",
    "andre": "2",
    "annet": "2",
    "tredje": "3",
    "fjerde": "4",
    "femte": "5",
    "sjette": "6",
    "syvende": "7",
    "sjuende": "7",
    "åttende": "8",
    "niende": "9",
    "tiende": "10",
}

# Mapping for query normalization (different format with period)
NORWEGIAN_ORDINALS_QUERY = {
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

# Roman numerals mapping (I-X)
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
    "x": "10",
}


def normalize_text_light(text: str) -> str:
    """
    Light normalization: standardize punctuation and whitespace characters,
    but PRESERVE paragraph boundaries (blank lines).
    """
    # Normalize dashes
    text = re.sub(r"[\u2013\u2014]", "-", text)
    # Normalize non-breaking spaces and tabs to regular spaces
    text = re.sub(r"[\u00A0\t\r\f]", " ", text)
    # Collapse multiple spaces on the same line to single space
    text = re.sub(r"[ ]+", " ", text)
    # Preserve blank lines but normalize them to exactly two newlines
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    text = text.strip()
    return text


def segment_paragraphs(text: str, document_id) -> List[Dict[str, Any]]:
    """
    Segment text into paragraphs, detect legal structure (§, ledd, etc.), and extract metadata.
    Supports:
    - Norwegian legal documents with § symbols and ledd structure
    - General documents without legal structure (fallback to paragraph-based chunking)
    - Numeric ledd: "1. ledd", "2. ledd"
    - Norwegian ordinal ledd: "første ledd", "andre ledd", "tredje ledd", etc.
    - Roman numeral ledd: "i. ledd", "ii. ledd", etc.
    - Preserves paragraph boundaries for sections without ledd

    Returns a list of dicts with: section_reference, document_id, paragraph_id, text
    """
    # Regex for Norwegian legal sections: § 1, § 2-3, § 4a, etc.
    section_pattern = re.compile(r"(§\s*\d+[a-zA-Z\-\d]*)([^§]*)", re.MULTILINE | re.DOTALL)
    segments = []

    # Check if document has § symbols (Norwegian legal document)
    section_matches = list(section_pattern.finditer(text))

    if section_matches:
        # Process as Norwegian legal document with § symbols
        for match in section_matches:
            section_ref = match.group(1).strip()
            section_text = match.group(2).strip()

            # Build comprehensive ledd pattern supporting numeric, ordinal, and roman forms
            # Pattern captures:
            # 1. Numeric: "1. ledd", "2. ledd"
            # 2. Ordinal words: "første ledd", "andre ledd", "tredje ledd", etc.
            # 3. Roman numerals: "i. ledd", "ii. ledd", etc.
            ordinal_words = "|".join(NORWEGIAN_ORDINALS.keys())
            roman_pattern = "|".join(ROMAN_NUMERALS.keys())

            ledd_pattern = re.compile(
                rf"((\d+)\.\s*ledd|({ordinal_words})\s+ledd|({roman_pattern})\.\s*ledd)(.*?)(?=\d+\.\s*ledd|(?:{ordinal_words})\s+ledd|(?:{roman_pattern})\.\s*ledd|$)",
                re.DOTALL | re.IGNORECASE
            )

            ledd_matches = list(ledd_pattern.finditer(section_text))

            if ledd_matches:
                # Section has ledd subsections
                for ledd_match in ledd_matches:
                    ledd_full = ledd_match.group(1).strip()
                    numeric_ledd = ledd_match.group(2)  # Numeric form like "1"
                    ordinal_ledd = ledd_match.group(3)  # Ordinal word like "første"
                    roman_ledd = ledd_match.group(4)    # Roman numeral like "i"
                    para_text = ledd_match.group(5).strip()

                    # Normalize ledd reference to include number
                    if numeric_ledd:
                        normalized_ledd = f"{numeric_ledd}. ledd"
                    elif ordinal_ledd:
                        ledd_number = NORWEGIAN_ORDINALS.get(ordinal_ledd.lower(), "?")
                        normalized_ledd = f"{ordinal_ledd.lower()} ledd ({ledd_number}. ledd)"
                    elif roman_ledd:
                        ledd_number = ROMAN_NUMERALS.get(roman_ledd.lower(), "?")
                        normalized_ledd = f"{roman_ledd.lower()}. ledd ({ledd_number}. ledd)"
                    else:
                        normalized_ledd = ledd_full

                    paragraph_id = str(uuid.uuid4())
                    segments.append({
                        "section_reference": f"{section_ref} {normalized_ledd}",
                        "document_id": document_id,
                        "paragraph_id": paragraph_id,
                        "text": para_text
                    })
            else:
                # No ledd found - split by paragraph boundaries (blank lines)
                paragraphs = [p.strip() for p in section_text.split("\n\n") if p.strip()]

                if len(paragraphs) > 1:
                    # Multiple paragraphs - create separate segments
                    for idx, para_text in enumerate(paragraphs, 1):
                        paragraph_id = str(uuid.uuid4())
                        segments.append({
                            "section_reference": f"{section_ref} (paragraph {idx})",
                            "document_id": document_id,
                            "paragraph_id": paragraph_id,
                            "text": para_text
                        })
                elif len(paragraphs) == 1:
                    # Single paragraph
                    paragraph_id = str(uuid.uuid4())
                    segments.append({
                        "section_reference": section_ref,
                        "document_id": document_id,
                        "paragraph_id": paragraph_id,
                        "text": paragraphs[0]
                    })
                # else: empty section, skip
    else:
        # FALLBACK: No § symbols found - process as general document
        # Split by paragraph boundaries (blank lines) and create chunks
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

        # If no paragraph breaks, split by sentences or fixed-size chunks
        if len(paragraphs) == 0:
            # No paragraph breaks - split into sentences
            sentences = re.split(r'(?<=[.!?])\s+', text.strip())
            # Group sentences into chunks of ~500 words
            chunk_size = 500
            current_chunk = []
            current_word_count = 0

            for sentence in sentences:
                word_count = len(sentence.split())
                if current_word_count + word_count > chunk_size and current_chunk:
                    # Save current chunk
                    chunk_text = " ".join(current_chunk)
                    paragraph_id = str(uuid.uuid4())
                    segments.append({
                        "section_reference": f"Chunk {len(segments) + 1}",
                        "document_id": document_id,
                        "paragraph_id": paragraph_id,
                        "text": chunk_text
                    })
                    current_chunk = [sentence]
                    current_word_count = word_count
                else:
                    current_chunk.append(sentence)
                    current_word_count += word_count

            # Add remaining chunk
            if current_chunk:
                chunk_text = " ".join(current_chunk)
                paragraph_id = str(uuid.uuid4())
                segments.append({
                    "section_reference": f"Chunk {len(segments) + 1}",
                    "document_id": document_id,
                    "paragraph_id": paragraph_id,
                    "text": chunk_text
                })
        else:
            # Has paragraph breaks - use them as chunks
            for idx, para_text in enumerate(paragraphs, 1):
                # Skip very short paragraphs (less than 20 words)
                if len(para_text.split()) < 20:
                    continue

                paragraph_id = str(uuid.uuid4())
                segments.append({
                    "section_reference": f"Paragraph {idx}",
                    "document_id": document_id,
                    "paragraph_id": paragraph_id,
                    "text": para_text
                })

    return segments


def preprocess_document(text: str, document_id) -> List[Dict[str, Any]]:
    """
    Full preprocessing pipeline: light normalization (preserving paragraph boundaries) and segment.
    """
    # Use light normalization to preserve paragraph structure
    normalized = normalize_text_light(text)
    return segment_paragraphs(normalized, document_id)


def normalize_norwegian_legal_query(query: str) -> str:
    """
    Normalize Norwegian legal queries: convert ordinals, Roman numerals, and standardize section references.
    """
    # Convert Norwegian ordinal words to numeric form
    for word, numeric in NORWEGIAN_ORDINALS_QUERY.items():
        # Match whole words only
        query = re.sub(rf'\b{word}\b', numeric, query, flags=re.IGNORECASE)

    # Convert Roman numerals (case-insensitive, word boundaries)
    for roman, numeric in ROMAN_NUMERALS.items():
        query = re.sub(rf'\b{roman}\b', numeric, query, flags=re.IGNORECASE)

    # Standardize section references (§)
    query = re.sub(r'paragraf\s+(\d+)', r'§ \1', query, flags=re.IGNORECASE)
    query = re.sub(r'§\s*(\d+)', r'§ \1', query)  # normalize spacing after §

    return query
