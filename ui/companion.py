"""
ui/companion.py
Desktop companion window — always-on-top, transparent background,
animated sprite with a chat input bar.
Run this as the main UI entry point.
"""

import pygame
import threading
import sys
import os
from pathlib import Path

# Add parent to path so imports work
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.agent import process
from config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, COMPANION_NAME, SPRITES_DIR

# ── Colors ─────────────────────────────────────────────────────────────────
TRANSPARENT   = (0, 0, 0, 0)
BG_COLOR      = (18, 18, 28)       # dark background for the window
ACCENT        = (138, 110, 255)    # purple
TEXT_COLOR    = (220, 220, 235)
INPUT_BG      = (30, 30, 45)
BUBBLE_BG     = (35, 35, 55)
BUBBLE_BORDER = (80, 70, 130)


class AnimatedSprite:
    """Simple sprite with idle animation frames."""
    def __init__(self, size=(180, 180)):
        self.size = size
        self.frame = 0
        self.tick = 0
        self.frames = self._generate_placeholder_frames()

    def _generate_placeholder_frames(self) -> list:
        """
        Generate placeholder circle sprites until you add real art.
        Replace SPRITES_DIR/*.png files with your actual character frames.
        """
        frames = []
        colors = [
            (138, 110, 255), (150, 120, 255),
            (160, 130, 255), (150, 120, 255),
        ]
        for i, col in enumerate(colors):
            surf = pygame.Surface(self.size, pygame.SRCALPHA)
            cx, cy = self.size[0] // 2, self.size[1] // 2
            # Body
            pygame.draw.circle(surf, col, (cx, cy + 20), 60)
            # Head
            head_y = cy - 40 + (i % 2) * 3   # subtle bob
            pygame.draw.circle(surf, col, (cx, head_y), 42)
            # Eyes
            pygame.draw.circle(surf, (255, 255, 255), (cx - 14, head_y - 5), 8)
            pygame.draw.circle(surf, (255, 255, 255), (cx + 14, head_y - 5), 8)
            pupil_y = head_y - 4 + (i % 2)
            pygame.draw.circle(surf, (20, 10, 50), (cx - 14, pupil_y), 4)
            pygame.draw.circle(surf, (20, 10, 50), (cx + 14, pupil_y), 4)
            frames.append(surf)
        return frames

    def update(self):
        self.tick += 1
        if self.tick >= FPS // 4:   # animate at ~7.5fps
            self.tick = 0
            self.frame = (self.frame + 1) % len(self.frames)

    def draw(self, surface, x, y):
        surface.blit(self.frames[self.frame], (x, y))


class ChatBubble:
    def __init__(self, font, max_width=260):
        self.font = font
        self.max_width = max_width
        self.text = ""
        self.lines = []
        self.alpha = 0
        self.visible = False

    def set_text(self, text: str):
        self.text = text
        self.lines = self._wrap(text)
        self.alpha = 255
        self.visible = True

    def _wrap(self, text: str) -> list:
        words = text.split()
        lines, current = [], ""
        for word in words:
            test = (current + " " + word).strip()
            if self.font.size(test)[0] <= self.max_width - 24:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines[:6]   # max 6 lines in bubble

    def draw(self, surface, x, y):
        if not self.visible or not self.lines:
            return
        lh = self.font.get_linesize()
        bw = self.max_width
        bh = len(self.lines) * lh + 20
        bubble = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(bubble, (*BUBBLE_BG, 220), (0, 0, bw, bh), border_radius=12)
        pygame.draw.rect(bubble, (*BUBBLE_BORDER, 180), (0, 0, bw, bh), 1, border_radius=12)
        for i, line in enumerate(self.lines):
            txt = self.font.render(line, True, TEXT_COLOR)
            bubble.blit(txt, (12, 10 + i * lh))
        surface.blit(bubble, (x, y))


class InputBar:
    def __init__(self, font, rect):
        self.font = font
        self.rect = pygame.Rect(rect)
        self.text = ""
        self.active = True
        self.cursor_visible = True
        self.cursor_tick = 0

    def handle_event(self, event) -> str | None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                submitted = self.text.strip()
                self.text = ""
                return submitted if submitted else None
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                if len(self.text) < 200:
                    self.text += event.unicode
        return None

    def update(self):
        self.cursor_tick += 1
        if self.cursor_tick > FPS // 2:
            self.cursor_visible = not self.cursor_visible
            self.cursor_tick = 0

    def draw(self, surface):
        pygame.draw.rect(surface, INPUT_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, BUBBLE_BORDER, self.rect, 1, border_radius=8)
        display = self.text + ("|" if self.cursor_visible else " ")
        txt = self.font.render(display, True, TEXT_COLOR)
        surface.blit(txt, (self.rect.x + 10, self.rect.y + 8))


class CompanionWindow:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT), pygame.NOFRAME
        )
        pygame.display.set_caption(COMPANION_NAME)

        self.font_sm  = pygame.font.SysFont("segoeui", 13)
        self.font_med = pygame.font.SysFont("segoeui", 14)

        self.sprite  = AnimatedSprite(size=(160, 160))
        self.bubble  = ChatBubble(self.font_sm, max_width=270)
        self.bar     = InputBar(
            self.font_med,
            rect=(10, WINDOW_HEIGHT - 48, WINDOW_WIDTH - 20, 36),
        )

        self.thinking = False
        self.drag_offset = None
        self.clock = pygame.time.Clock()

    def _send_to_ai(self, user_text: str):
        """Run AI in background thread so the UI stays responsive."""
        self.thinking = True
        self.bubble.set_text("Thinking...")
        try:
            response = process(user_text)
            self.bubble.set_text(response[:300])
        except Exception as e:
            self.bubble.set_text(f"Error: {e}")
        finally:
            self.thinking = False

    def run(self):
        self.bubble.set_text(f"Hi! I'm {COMPANION_NAME}. How can I help?")

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                # Window dragging
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    if my < WINDOW_HEIGHT - 60:   # drag from top area
                        self.drag_offset = (mx, my)
                if event.type == pygame.MOUSEBUTTONUP:
                    self.drag_offset = None
                if event.type == pygame.MOUSEMOTION and self.drag_offset:
                    wx, wy = pygame.display.get_wm_info().get("window", (0, 0)), 0
                    # Note: full window dragging needs platform-specific handling
                    pass

                # Close on Escape
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False

                # Input bar
                if not self.thinking:
                    submitted = self.bar.handle_event(event)
                    if submitted:
                        t = threading.Thread(
                            target=self._send_to_ai, args=(submitted,), daemon=True
                        )
                        t.start()

            # ── Update ─────────────────────────────────────────────────────
            self.sprite.update()
            self.bar.update()

            # ── Draw ───────────────────────────────────────────────────────
            self.screen.fill(BG_COLOR)

            # Name tag
            name_txt = self.font_sm.render(COMPANION_NAME, True, ACCENT)
            self.screen.blit(name_txt, (10, 10))

            # Sprite (centered)
            sx = (WINDOW_WIDTH - 160) // 2
            self.sprite.draw(self.screen, sx, 30)

            # Chat bubble
            self.bubble.draw(self.screen, 10, 200)

            # Thinking indicator
            if self.thinking:
                dots = "." * ((pygame.time.get_ticks() // 400) % 4)
                think_txt = self.font_sm.render(f"Thinking{dots}", True, ACCENT)
                self.screen.blit(think_txt, (10, 370))

            # Input bar
            self.bar.draw(self.screen)

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


if __name__ == "__main__":
    CompanionWindow().run()
