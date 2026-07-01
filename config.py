import os
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR    = Path(__file__).parent
DATA_DIR    = BASE_DIR / "data"
MEMORY_DB   = DATA_DIR / "memories" / "memory.db"
RULES_FILE  = DATA_DIR / "rules" / "rules.json"
VECTOR_DIR  = DATA_DIR / "vectordb"
ASSETS_DIR  = BASE_DIR / "assets"
SPRITES_DIR = ASSETS_DIR / "sprites"

# ── Model ──────────────────────────────────────────────────────────────────
OLLAMA_HOST  = "http://localhost:11434"
MODEL_NAME   = "qwen2.5:3b"   # swap to llama3.2:1b if too slow on your CPU
MAX_TOKENS   = 1024
TEMPERATURE  = 0.7

# ── Memory ─────────────────────────────────────────────────────────────────
MAX_MEMORIES_PER_QUERY = 5     # how many memories to inject per turn
MEMORY_SIMILARITY_THRESHOLD = 0.6

# ── RAG ────────────────────────────────────────────────────────────────────
RAG_COLLECTION     = "aria_knowledge"
RAG_CHUNK_SIZE     = 400       # characters per chunk
RAG_CHUNK_OVERLAP  = 50
MAX_RAG_RESULTS    = 3

# ── Companion name ─────────────────────────────────────────────────────────
COMPANION_NAME = "Aria"

# ── UI ─────────────────────────────────────────────────────────────────────
WINDOW_WIDTH  = 300
WINDOW_HEIGHT = 400
FPS           = 30
