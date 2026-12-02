import math
import pygame
from config import ARM_COLORS, PANEL_X


class Slider:
    def __init__(self, x: int, y: int, width: int, min_val: float, max_val: float, initial_val: float, label: str, step: float = 0.0, accent_color: tuple[int, int, int] = (0, 200, 180)):
        self.rect = pygame.Rect(x, y, width, 5)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial_val
        self.label = label
        self.step = step
        self.accent_color = accent_color
        self.dragging = False
        self.knob_radius = 7

    def _val_to_x(self) -> int:
        ratio = (self.val - self.min_val) / (self.max_val - self.min_val)
        return int(self.rect.x + ratio * self.rect.width)

    def _x_to_val(self, mouse_x: int) -> float:
        clamped_x = max(self.rect.x, min(mouse_x, self.rect.right))
        ratio = (clamped_x - self.rect.x) / self.rect.width
        raw_val = self.min_val + ratio * (self.max_val - self.min_val)
        if self.step > 0:
            raw_val = round(raw_val / self.step) * self.step
        return max(self.min_val, min(self.max_val, raw_val))

    def handle_event(self, event: pygame.event.Event) -> str:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            knob_x, knob_y = self._val_to_x(), self.rect.centery
            if self.rect.inflate(16, 20).collidepoint(event.pos) or (event.pos[0] - knob_x) ** 2 + (event.pos[1] - knob_y) ** 2 <= (self.knob_radius + 5) ** 2:
                self.dragging = True
                self.val = self._x_to_val(event.pos[0])
                return "started"
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            new_val = self._x_to_val(event.pos[0])
            if new_val != self.val:
                self.val = new_val
                return "changed"
        return "none"

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        label_surf = font.render(self.label, True, (200, 205, 220))
        val_surf = font.render(f"{self.val:.2f}", True, self.accent_color)
        surface.blit(label_surf, (self.rect.x, self.rect.y - 19))
        surface.blit(val_surf, (self.rect.right - val_surf.get_width(), self.rect.y - 19))
        pygame.draw.rect(surface, (70, 75, 90), self.rect, border_radius=3)
        knob_x = self._val_to_x()
        pygame.draw.rect(surface, self.accent_color, (self.rect.x, self.rect.y, knob_x - self.rect.x, self.rect.height), border_radius=3)
        pygame.draw.circle(surface, (255, 255, 255) if self.dragging else self.accent_color, (knob_x, self.rect.centery), self.knob_radius)


class Button:
    def __init__(self, x: int, y: int, width: int, height: int, text: str):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            return True
        return False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        bg_color = (0, 220, 180) if self.hovered else (0, 180, 150)
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
        text_surf = font.render(self.text, True, (15, 20, 25))
        surface.blit(text_surf, text_surf.get_rect(center=self.rect.center))


def create_arm_sliders(arms: list[dict]) -> list[dict]:
    """MODEボタン(y=12..44)と重ならないよう、開始位置を y=78 に下げて配置"""
    sliders = []
    arm_gap = 180 if len(arms) >= 3 else 220
    for i, arm in enumerate(arms):
        color = ARM_COLORS[i % len(ARM_COLORS)]
        base_y = 78 + i * arm_gap
        sliders.append({"arm_idx": i, "param": "r", "slider": Slider(PANEL_X + 25, base_y, 280, 0.0, 170.0, arm["r"], f"Arm {i+1} Radius (r)", accent_color=color)})
        sliders.append({"arm_idx": i, "param": "omega", "slider": Slider(PANEL_X + 25, base_y + 45, 280, -9.0, 9.0, arm["omega"], f"Arm {i+1} Speed (w)", step=1.0, accent_color=color)})
        sliders.append({"arm_idx": i, "param": "phi", "slider": Slider(PANEL_X + 25, base_y + 90, 280, 0.0, 2 * math.pi, arm["phi"], f"Arm {i+1} Phase (phi)", step=round(math.pi / 4, 2), accent_color=color)})
    return sliders