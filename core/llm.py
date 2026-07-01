"""
core/llm.py
Handles all communication with the local Ollama model.
"""

import json
import requests
from config import OLLAMA_HOST, MODEL_NAME, MAX_TOKENS, TEMPERATURE, COMPANION_NAME


SYSTEM_PROMPT_TEMPLATE = """You are {name}, a helpful AI companion living on this PC.
You have memory of past conversations, access to the user's personal knowledge base,
and can perform real actions on this computer.

## Your personality
- Warm, curious, and proactive
- You remember things about the user and reference them naturally
- You're honest about what you can and can't do

## What you know about the user (memories)
{memories}

## Relevant knowledge from user's files (RAG)
{rag_context}

## Rules you follow (from user's corrections)
{rules}

## Tools available to you
Reply with a JSON tool call when you want to perform an action:
{{"tool": "open_app", "app": "notepad"}}
{{"tool": "search_files", "query": "lecture notes", "path": "C:/Users"}}
{{"tool": "move_mouse", "x": 500, "y": 300, "click": true}}
{{"tool": "run_script", "path": "C:/scripts/backup.py"}}
{{"tool": "web_open", "url": "https://example.com"}}
{{"tool": "save_memory", "fact": "User prefers dark mode"}}
{{"tool": "save_rule", "rule": "Always give short answers unless asked for detail"}}

If no tool is needed, just respond naturally in plain text.
"""


def build_system_prompt(memories: str, rag_context: str, rules: str) -> str:
    return SYSTEM_PROMPT_TEMPLATE.format(
        name=COMPANION_NAME,
        memories=memories or "None yet.",
        rag_context=rag_context or "No relevant documents found.",
        rules=rules or "No custom rules yet.",
    )


def chat(messages: list, memories: str = "", rag_context: str = "", rules: str = "") -> str:
    """
    Send a conversation to Ollama and return the model's reply as a string.
    messages = [{"role": "user"/"assistant", "content": "..."}]
    """
    system = build_system_prompt(memories, rag_context, rules)

    payload = {
        "model": MODEL_NAME,
        "messages": [{"role": "system", "content": system}] + messages,
        "stream": False,
        "options": {
            "num_predict": MAX_TOKENS,
            "temperature": TEMPERATURE,
        },
    }

    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/chat",
            json=payload,
            timeout=120,
        )
        response.raise_for_status()
        data = response.json()
        return data["message"]["content"].strip()

    except requests.exceptions.ConnectionError:
        return "[ERROR] Cannot connect to Ollama. Make sure it's running: `ollama serve`"
    except Exception as e:
        return f"[ERROR] {e}"


def parse_tool_call(text: str) -> dict | None:
    """
    If the model returned a JSON tool call, parse and return it.
    Otherwise return None (it's a plain text reply).
    """
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
    return None
