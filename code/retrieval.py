import os
import glob
from pathlib import Path

# Load corpus into memory when module loads
CORPUS = []
DATA_DIR = Path(__file__).parent.parent / "data"

for filepath in DATA_DIR.rglob("*.md"):
    if filepath.name.lower() == "index.md":
        continue
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
            
        domain_name = "Unknown"
        category_name = "General"
        
        parts = filepath.relative_to(DATA_DIR).parts
        if len(parts) > 0:
            domain_name = parts[0].capitalize()
        if len(parts) > 1:
            category_name = parts[1].replace("-", " ").title()
            
        CORPUS.append({
            "domain": domain_name,
            "category": category_name,
            "title": filepath.stem.replace("-", " "),
            "content": content,
            "url": f"file://{filepath.absolute()}"
        })
    except Exception:
        pass

def _score_match(query_words: set, text: str) -> float:
    text_lower = text.lower()
    score = 0.0
    for word in query_words:
        if word in text_lower:
            score += 1.0
    return score

def search(query: str, domain: str = None, top_k: int = 5) -> list[dict]:
    """
    Search the support corpus for relevant articles using basic keyword matching.
    Returns a list of dictionaries with matching results.
    """
    query_words = set([w for w in query.lower().split() if len(w) > 3])
    
    scored_results = []
    for article in CORPUS:
        # Filter by domain if provided
        if domain and article["domain"].lower() != domain.lower():
            continue
            
        score = _score_match(query_words, article["content"]) + _score_match(query_words, article["title"]) * 2
        
        if score > 0:
            scored_results.append({**article, "score": score})
            
    # Sort by score descending
    scored_results.sort(key=lambda x: x["score"], reverse=True)
    return scored_results[:top_k]

def format_context(results: list[dict]) -> str:
    """
    Format the search results into a text context for the language model.
    """
    if not results:
        return "No relevant context found."
    
    context = ""
    for i, res in enumerate(results):
        context += f"Article {i+1}: {res.get('title', 'Untitled')}\n"
        context += f"Domain: {res.get('domain', 'Unknown')} | Category: {res.get('category', 'General')}\n"
        context += f"URL: {res.get('url', '')}\n"
        context += f"Content: {res.get('content', '')}\n"
        context += "-" * 40 + "\n"
        
    return context
