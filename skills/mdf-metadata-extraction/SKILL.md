---
description: This skill should be used when the user wants to "extract metadata from DOI", "fetch DOI metadata", "extract metadata from PDF", "parse paper metadata", "get metadata from publication", or needs to automatically populate dataset metadata from existing publications.
---

# Metadata Extraction for MDF Publishing

Automatically extract dataset metadata from DOIs or PDFs to reduce manual entry.

## From DOIs

Fetch metadata using the doi.org content negotiation API.

**Fetch command:**
```bash
curl -sLH "Accept: application/vnd.citationstyles.csl+json" "https://doi.org/10.1038/s41586-023-12345-6"
```

**Python implementation:**
```python
import requests

def fetch_doi_metadata(doi: str) -> dict:
    """Fetch metadata from doi.org for a given DOI."""
    url = f"https://doi.org/{doi}"
    headers = {"Accept": "application/vnd.citationstyles.csl+json"}

    response = requests.get(url, headers=headers, allow_redirects=True)
    response.raise_for_status()
    data = response.json()

    return {
        "title": data.get("title", ""),
        "authors": [
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in data.get("author", [])
        ],
        "abstract": data.get("abstract", ""),
        "publisher": data.get("publisher", ""),
        "doi": data.get("DOI", doi),
        "keywords": data.get("subject", []),
        "container_title": data.get("container-title", ""),
        "affiliations": extract_affiliations(data.get("author", [])),
    }

def extract_affiliations(authors: list) -> str:
    """Extract unique affiliations from author list."""
    affiliations = set()
    for author in authors:
        for aff in author.get("affiliation", []):
            if name := aff.get("name"):
                affiliations.add(name)
    return ", ".join(affiliations) if affiliations else ""
```

**Fields extracted:**
- Title
- Authors (with affiliations when available)
- Abstract → use as description
- Keywords/subjects
- Publisher
- Related DOI

## From PDFs

Extract metadata from research paper PDFs using text extraction and pattern matching.

**Required package:** `pdfplumber` or `PyMuPDF`

```python
import re
import pdfplumber

def extract_pdf_metadata(pdf_path: str) -> dict:
    """Extract metadata from a research paper PDF."""
    metadata = {}

    with pdfplumber.open(pdf_path) as pdf:
        # Embedded PDF metadata
        info = pdf.metadata or {}
        metadata["title"] = info.get("Title", "")
        metadata["authors"] = info.get("Author", "").split(",")

        # Extract text from first pages
        text = ""
        for page in pdf.pages[:5]:
            text += page.extract_text() or ""

        # Find DOIs in paper
        doi_pattern = r'10\.\d{4,}/[^\s\]>)"]+'
        metadata["dois"] = list(set(re.findall(doi_pattern, text)))

        # Find data repository URLs
        repo_patterns = [
            r'https?://zenodo\.org/record/\d+',
            r'https?://figshare\.com/articles/[^\s]+',
            r'https?://github\.com/[^\s]+',
            r'https?://doi\.org/10\.\d+/[^\s]+',
        ]
        metadata["data_urls"] = []
        for pattern in repo_patterns:
            metadata["data_urls"].extend(re.findall(pattern, text))

        # Find abstract
        abstract_match = re.search(
            r'(?:Abstract|ABSTRACT)[:\s]*(.{100,2000}?)(?=\n\n|\bIntroduction\b|\bINTRODUCTION\b)',
            text, re.DOTALL
        )
        if abstract_match:
            metadata["abstract"] = abstract_match.group(1).strip()

    return metadata
```

**Extraction approach:**
1. Check embedded PDF metadata (title, author, subject)
2. Extract text from first 5 pages
3. Pattern match for DOIs, repository URLs
4. Identify Abstract section
5. Look for Data Availability statements

## Combining Sources

When both DOI and PDF are available:

1. **DOI metadata** → Primary source (authoritative)
2. **PDF extraction** → Supplements with:
   - Data availability URLs
   - Additional DOIs referenced
   - Supplementary data locations
3. **Manual input** → Override or fill gaps

## Batch Extraction

For multiple DOIs:
```python
def fetch_multiple_dois(dois: list[str]) -> list[dict]:
    """Fetch metadata for multiple DOIs."""
    results = []
    for doi in dois:
        try:
            metadata = fetch_doi_metadata(doi.strip())
            results.append({"doi": doi, "metadata": metadata, "status": "success"})
        except Exception as e:
            results.append({"doi": doi, "error": str(e), "status": "failed"})
    return results
```

## Field Mapping to MDF

| Extracted Field | MDF Field |
|-----------------|-----------|
| title | title |
| authors | authors |
| affiliations | affiliations |
| abstract | description |
| doi | related_dois |
| keywords | keywords |
