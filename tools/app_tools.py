"""tools/app_tools.py — Launch and manage applications."""
import subprocess
import sys

APP_MAP = {
    "notepad":    "notepad.exe",
    "calculator": "calc.exe",
    "explorer":   "explorer.exe",
    "chrome":     "chrome",
    "browser":    "chrome",
    "terminal":   "cmd.exe",
    "cmd":        "cmd.exe",
    "vscode":     "code",
    "vlc":        "vlc",
}


def open_app(app_name: str) -> str:
    name = app_name.lower().strip()
    executable = APP_MAP.get(name, app_name)
    try:
        subprocess.Popen(executable, shell=True)
        return f"Opened: {executable}"
    except Exception as ex:
        return f"Failed to open '{app_name}': {ex}"


def run_script(path: str) -> str:
    try:
        result = subprocess.run(
            [sys.executable, path],
            capture_output=True, text=True, timeout=30
        )
        out = result.stdout[:500] or "(no output)"
        err = result.stderr[:200]
        return f"Output:\n{out}" + (f"\nErrors:\n{err}" if err else "")
    except subprocess.TimeoutExpired:
        return "Script timed out after 30 seconds."
    except Exception as ex:
        return f"Error running script: {ex}"
