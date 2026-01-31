import re

def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def split_by_sections(text: str):
    pattern = r"(Section\s+\d+|Article\s+\d+)"
    parts = re.split(pattern, text)

    chunks = []
    current = ""

    for part in parts:
        if re.match(pattern, part):
            if current:
                chunks.append(current.strip())
            current = part
        else:
            current += " " + part

    if current:
        chunks.append(current.strip())
        
    return chunks

def chunk_text(text: str, max_length=500, overlap=50):
    text = clean_text(text)
    paragraphs = split_by_sections(text)

    final_chunks = []

    for para in paragraphs:
        if len(para) <= max_length:
            final_chunks.append(para)

        else:
            start = 0
            while start < len(para):
                end = start + max_length
                chunk = para[start:end]
                final_chunks.append(chunk)
                start = end - overlap

    return final_chunks