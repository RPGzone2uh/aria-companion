"""
main.py
Entry point for Aria — your offline AI companion.

Usage:
  python main.py          → launch the companion UI
  python main.py --cli    → terminal chat (no UI, good for testing)
  python main.py --add-doc path/to/file.txt  → add a file to knowledge base
  python main.py --memories                  → list all saved memories
  python main.py --rules                     → list all behavior rules
"""

import sys
import argparse
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def setup():
    """Initialize all databases on first run."""
    from core import memory, rag, rules
    memory.init_db()
    from config import MEMORY_DB, RULES_FILE, VECTOR_DIR
    VECTOR_DIR.mkdir(parents=True, exist_ok=True)
    console.print("[green]✓[/green] Aria systems initialized.")


def run_cli():
    """Terminal-based chat loop — great for testing before the UI is ready."""
    from core.agent import process
    from config import COMPANION_NAME

    console.print(Panel(
        f"[bold purple]{COMPANION_NAME}[/bold purple] — Offline AI Companion\n"
        "[dim]Type your message and press Enter. Type 'exit' to quit.[/dim]",
        border_style="purple"
    ))

    while True:
        try:
            user_input = console.input("[bold cyan]You:[/bold cyan] ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye![/dim]")
            break

        if not user_input:
            continue
        if user_input.lower() in ("exit", "quit", "bye"):
            console.print("[dim]Goodbye![/dim]")
            break

        console.print(f"[dim]{COMPANION_NAME} is thinking...[/dim]")
        response = process(user_input)
        console.print(Panel(response, title=f"[purple]{COMPANION_NAME}[/purple]", border_style="dim"))


def run_ui():
    """Launch the graphical companion window."""
    from ui.companion import CompanionWindow
    CompanionWindow().run()


def add_document(path: str):
    """Add a file to the RAG knowledge base."""
    from core.rag import add_file
    add_file(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Aria — Offline AI Companion")
    parser.add_argument("--cli",       action="store_true", help="Run in terminal mode")
    parser.add_argument("--add-doc",   metavar="PATH",      help="Add a file to knowledge base")
    parser.add_argument("--memories",  action="store_true", help="List all memories")
    parser.add_argument("--rules",     action="store_true", help="List all behavior rules")
    args = parser.parse_args()

    setup()

    if args.add_doc:
        add_document(args.add_doc)
    elif args.memories:
        from core.memory import list_all_memories
        list_all_memories()
    elif args.rules:
        from core.rules import list_rules
        list_rules()
    elif args.cli:
        run_cli()
    else:
        run_ui()
