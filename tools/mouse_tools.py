"""tools/mouse_tools.py — Controlled mouse and keyboard actions."""
import time

try:
    import pyautogui
    pyautogui.FAILSAFE = True   # move mouse to corner to abort!
    pyautogui.PAUSE = 0.3       # small delay between actions for safety
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False


def move_mouse(x: int, y: int, click: bool = False, button: str = "left") -> str:
    if not PYAUTOGUI_AVAILABLE:
        return "[mouse_tools] pyautogui not installed."
    try:
        pyautogui.moveTo(x, y, duration=0.4)
        if click:
            pyautogui.click(button=button)
            return f"Moved to ({x},{y}) and clicked."
        return f"Moved mouse to ({x},{y})."
    except Exception as ex:
        return f"Mouse error: {ex}"


def type_text(text: str) -> str:
    if not PYAUTOGUI_AVAILABLE:
        return "[mouse_tools] pyautogui not installed."
    try:
        pyautogui.typewrite(text, interval=0.05)
        return f"Typed: {text[:50]}..."
    except Exception as ex:
        return f"Type error: {ex}"


def take_screenshot(save_path: str = "screenshot.png") -> str:
    if not PYAUTOGUI_AVAILABLE:
        return "[mouse_tools] pyautogui not installed."
    try:
        img = pyautogui.screenshot()
        img.save(save_path)
        return f"Screenshot saved to {save_path}"
    except Exception as ex:
        return f"Screenshot error: {ex}"
