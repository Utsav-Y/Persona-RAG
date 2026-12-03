import os
import requests
from bs4 import BeautifulSoup
import PyPDF2

def load_text_or_md(filepath: str) -> str:
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()

def load_pdf(filepath: str) -> str:
    text = ""
    with open(filepath, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def fetch_url(url: str) -> str:
    response = requests.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    # Extract text from paragraphs
    paragraphs = soup.find_all('p')
    return "\n".join([p.get_text() for p in paragraphs])

def load_document(source: str, source_type: str) -> str:
    """
    Load a document based on its type.
    source: filepath or url
    source_type: 'txt', 'md', 'pdf', 'url'
    """
    if source_type in ['txt', 'md']:
        return load_text_or_md(source)
    elif source_type == 'pdf':
        return load_pdf(source)
    elif source_type == 'url':
        return fetch_url(source)
    else:
        raise ValueError(f"Unsupported source type: {source_type}")
