# Aria — Offline AI Companion

A desktop AI companion that runs 100% offline, remembers you over time,
and can perform real tasks on your PC.

## Quick Start

### 1. Install Ollama
Download from https://ollama.com/download and install.

### 2. Pull the model
```
ollama pull qwen2.5:3b
```

### 3. Install Python dependencies
```
pip install -r requirements.txt
```

### 4. Test in terminal first
```
python main.py --cli
```

### 5. Launch the full companion UI
```
python main.py
```

## Commands
| Command | What it does |
|---------|-------------|
| `python main.py` | Launch companion window |
| `python main.py --cli` | Terminal chat (for testing) |
| `python main.py --add-doc notes.txt` | Add file to knowledge base |
| `python main.py --memories` | See what Aria remembers |
| `python main.py --rules` | See custom behavior rules |

## Project Structure
```
aria/
├── main.py              # Entry point
├── config.py            # All settings
├── requirements.txt     # Dependencies
├── core/
│   ├── llm.py           # Ollama interface
│   ├── memory.py        # SQLite long-term memory
│   ├── rag.py           # ChromaDB knowledge base
│   ├── rules.py         # Behavior rules from corrections
│   └── agent.py         # Main orchestration loop
├── tools/
│   ├── file_tools.py    # File search & management
│   ├── app_tools.py     # App launching & scripts
│   ├── mouse_tools.py   # Mouse/keyboard control
│   └── web_tools.py     # Web browser automation
├── ui/
│   └── companion.py     # Desktop companion window
├── assets/sprites/      # Put your character sprites here
└── data/
    ├── memories/        # SQLite DB (auto-created)
    ├── rules/           # rules.json (auto-created)
    └── vectordb/        # ChromaDB (auto-created)
```

## Teach Aria new things
Just tell her in conversation:
- "Remember that I prefer dark mode" → saved to memory
- "Always give concise answers" → saved as a rule
- `python main.py --add-doc C:/notes/study.txt` → added to knowledge base
