"""tools/file_tools.py — File search and basic management."""
import os
import shutil
from pathlib import Path


def search_files(query: str, path: str = str(Path.home()), extensions: list = None) -> str:
    results = []
    search_path = Path(path)
    query_lower = query.lower()

    for root, dirs, files in os.walk(search_path):
        dirs[:] = [d for d in dirs if not d.startswith('.')]  # skip hidden
        for fname in files:
            if query_lower in fname.lower():
                if extensions is None or any(fname.endswith(e) for e in extensions):
                    full = os.path.join(root, fname)
                    results.append(full)
        if len(results) >= 20:
            break

    if not results:
        return f"No files matching '{query}' found in {path}."
    return "\n".join(results[:20])


def list_directory(path: str) -> str:
    try:
        entries = list(Path(path).iterdir())
        lines = []
        for e in sorted(entries)[:30]:
            tag = "[DIR]" if e.is_dir() else "[FILE]"
            lines.append(f"{tag} {e.name}")
        return "\n".join(lines)
    except Exception as ex:
        return f"Error: {ex}"


def read_file(path: str, max_chars: int = 2000) -> str:
    try:
        text = Path(path).read_text(encoding="utf-8", errors="ignore")
        return text[:max_chars] + ("..." if len(text) > max_chars else "")
    except Exception as ex:
        return f"Error reading file: {ex}"
