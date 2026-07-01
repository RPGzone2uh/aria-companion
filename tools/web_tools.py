"""tools/web_tools.py — Web automation via Playwright."""
import subprocess


def web_open(url: str) -> str:
    """Open a URL in the default browser."""
    import webbrowser
    webbrowser.open(url)
    return f"Opened in browser: {url}"


def web_search(query: str) -> str:
    """Open a Google search in the browser."""
    import webbrowser
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Searching for: {query}"
