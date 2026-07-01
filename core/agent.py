"""
core/agent.py
The orchestration loop — the brain's controller.
Takes user input → loads context → calls LLM → handles tool calls → returns response.
"""

from core import llm, memory, rag, rules
from tools import file_tools, app_tools, mouse_tools, web_tools


def _execute_tool(tool_call: dict) -> str:
    """Route a parsed tool call to the correct function."""
    tool = tool_call.get("tool", "")

    if tool == "save_memory":
        fact = tool_call.get("fact", "")
        memory.save_memory(fact)
        return f"I'll remember that: {fact}"

    elif tool == "save_rule":
        rule = tool_call.get("rule", "")
        rules.save_rule(rule)
        return f"Got it — I've updated how I'll behave: {rule}"

    elif tool == "search_files":
        return file_tools.search_files(
            query=tool_call.get("query", ""),
            path=tool_call.get("path", ""),
        )

    elif tool == "list_directory":
        return file_tools.list_directory(tool_call.get("path", "."))

    elif tool == "read_file":
        return file_tools.read_file(tool_call.get("path", ""))

    elif tool == "open_app":
        return app_tools.open_app(tool_call.get("app", ""))

    elif tool == "run_script":
        return app_tools.run_script(tool_call.get("path", ""))

    elif tool == "move_mouse":
        return mouse_tools.move_mouse(
            x=tool_call.get("x", 0),
            y=tool_call.get("y", 0),
            click=tool_call.get("click", False),
            button=tool_call.get("button", "left"),
        )

    elif tool == "type_text":
        return mouse_tools.type_text(tool_call.get("text", ""))

    elif tool == "screenshot":
        return mouse_tools.take_screenshot(tool_call.get("path", "screenshot.png"))

    elif tool == "web_open":
        return web_tools.web_open(tool_call.get("url", ""))

    elif tool == "web_search":
        return web_tools.web_search(tool_call.get("query", ""))

    else:
        return f"[Agent] Unknown tool: {tool}"


def process(user_input: str) -> str:
    """
    Full pipeline for one conversation turn:
    1. Load memories relevant to the input
    2. Search RAG knowledge base
    3. Load behavior rules
    4. Call the LLM
    5. Handle tool calls if any
    6. Save this turn to conversation history
    7. Return the final response
    """
    # ── 1. Build context ───────────────────────────────────────────────────
    relevant_memories = memory.search_memories(user_input)
    rag_context       = rag.query(user_input)
    all_rules         = rules.get_all_rules()
    history           = memory.get_recent_history(turns=8)

    # ── 2. Call the LLM ────────────────────────────────────────────────────
    messages = history + [{"role": "user", "content": user_input}]
    response = llm.chat(
        messages=messages,
        memories=relevant_memories,
        rag_context=rag_context,
        rules=all_rules,
    )

    # ── 3. Check for tool call ─────────────────────────────────────────────
    tool_call = llm.parse_tool_call(response)
    if tool_call:
        tool_result = _execute_tool(tool_call)
        # Feed result back to LLM so it can give a natural reply
        messages.append({"role": "assistant", "content": response})
        messages.append({"role": "user", "content": f"[Tool result]: {tool_result}"})
        response = llm.chat(messages=messages, memories=relevant_memories,
                            rag_context=rag_context, rules=all_rules)

    # ── 4. Save to history ─────────────────────────────────────────────────
    memory.save_conversation_turn("user", user_input)
    memory.save_conversation_turn("assistant", response)

    return response
