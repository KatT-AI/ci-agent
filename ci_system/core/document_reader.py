"""
Document reader for vendor PDFs stored in local vendor_docs/ folder.
Used during the DO phase of PDCA when engineers need to look up machine documentation.
"""

import os
import logging

logger = logging.getLogger(__name__)

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_VENDOR_DOCS_DIR = os.path.join(_PROJECT_ROOT, 'vendor_docs')


def _resolve_folder(folder):
    return folder or DEFAULT_VENDOR_DOCS_DIR


def list_vendor_docs(folder=None):
    target = _resolve_folder(folder)
    if not os.path.exists(target):
        return []
    files = []
    for f in sorted(os.listdir(target)):
        if f.lower().endswith('.pdf'):
            path = os.path.join(target, f)
            files.append({
                "filename": f,
                "size_mb": round(os.path.getsize(path) / (1024 * 1024), 2)
            })
    return files


def get_pdf_info(filename, folder=None):
    path = os.path.join(_resolve_folder(folder), filename)
    if not os.path.exists(path):
        return {"error": f"File not found: {filename}"}
    try:
        import fitz
        doc = fitz.open(path)
        info = {
            "filename": filename,
            "pages": doc.page_count,
            "size_mb": round(os.path.getsize(path) / (1024 * 1024), 2),
            "title": doc.metadata.get("title", ""),
            "author": doc.metadata.get("author", ""),
            "subject": doc.metadata.get("subject", ""),
        }
        doc.close()
        return info
    except Exception as e:
        return {"error": str(e)}


def search_in_pdf(filename, query, folder=None, max_results=20):
    path = os.path.join(_resolve_folder(folder), filename)
    if not os.path.exists(path):
        return {"error": f"File not found: {filename}"}
    try:
        import fitz
        doc = fitz.open(path)
        query_lower = query.lower()
        results = []

        for page_num in range(doc.page_count):
            if len(results) >= max_results:
                break
            text = doc[page_num].get_text()
            if query_lower in text.lower():
                idx = text.lower().find(query_lower)
                start = max(0, idx - 200)
                end = min(len(text), idx + 200)
                snippet = text[start:end].strip().replace('\n', ' ')
                results.append({"page": page_num + 1, "snippet": f"...{snippet}..."})

        doc.close()
        return {
            "filename": filename,
            "query": query,
            "total_matches": len(results),
            "note": "Showing first match per page" if len(results) == max_results else None,
            "results": results,
        }
    except Exception as e:
        return {"error": str(e)}


def extract_pdf_pages(filename, start_page, end_page, folder=None):
    path = os.path.join(_resolve_folder(folder), filename)
    if not os.path.exists(path):
        return {"error": f"File not found: {filename}"}
    try:
        import fitz
        doc = fitz.open(path)
        total = doc.page_count

        start = max(1, int(start_page))
        end = min(total, int(end_page))

        if start > end:
            doc.close()
            return {"error": f"Invalid range: {start_page}-{end_page} (doc has {total} pages)"}

        pages = []
        for i in range(start - 1, end):
            text = doc[i].get_text()
            pages.append({"page": i + 1, "text": text[:4000] if len(text) > 4000 else text})

        doc.close()
        return {
            "filename": filename,
            "total_pages_in_doc": total,
            "pages_extracted": f"{start}-{end}",
            "pages": pages,
        }
    except Exception as e:
        return {"error": str(e)}
