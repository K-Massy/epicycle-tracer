import math
import pygame
from config import ARM_COLORS, PANEL_X


class Slider:
    def __init__(self, x: int, y: int, width: int, min_val: float, max_val: float, initial_val: float, label: str, step: float = 0.0, fine_step: float = 1.0, accent_color: tuple[int, int, int] = (0, 200, 180)):
        # 右端に [-][+] ボタン（各20px幅）を置くため、バーの幅を少し調整
        self.btn_size = 18
        bar_width = width - (self.btn_size * 2 + 12)
        self.rect = pygame.Rect(x, y, bar_width, 5)
        self.minus_rect = pygame.Rect(self.rect.right + 8, y - 7, self.btn_size, self.btn_size)
        self.plus_rect = pygame.Rect(self.minus_rect.right + 4, y - 7, self.btn_size, self.btn_size)

        self.min_val = min_val
        self.max_val = max_val
        self.val = initial_val
        self.label = label
        self.step = step
        self.fine_step = step if step > 0 else fine_step  # ボタン1回あたりの変化量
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
            # [-] ボタンのクリック判定
            if self.minus_rect.collidepoint(event.pos):
                self.val = max(self.min_val, round(self.val - self.fine_step, 3))
                return "started"
            # [+] ボタンのクリック判定
            if self.plus_rect.collidepoint(event.pos):
                self.val = min(self.max_val, round(self.val + self.fine_step, 3))
                return "started"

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
        surface.blit(label_surf, (self.rect.x, self.rect.y - 20))
        surface.blit(val_surf, (self.plus_rect.right - val_surf.get_width(), self.rect.y - 20))

        # バーとつまみ
        pygame.draw.rect(surface, (70, 75, 90), self.rect, border_radius=3)
        knob_x = self._val_to_x()
        pygame.draw.rect(surface, self.accent_color, (self.rect.x, self.rect.y, knob_x - self.rect.x, self.rect.height), border_radius=3)
        pygame.draw.circle(surface, (255, 255, 255) if self.dragging else self.accent_color, (knob_x, self.rect.centery), self.knob_radius)

        # [-] [+] 微調整ボタンの描画
        for rect, symbol in ((self.minus_rect, "-"), (self.plus_rect, "+")):
            pygame.draw.rect(surface, (50, 55, 70), rect, border_radius=4)
            pygame.draw.rect(surface, (90, 95, 115), rect, 1, border_radius=4)
            sym_surf = font.render(symbol, True, (230, 235, 245))
            surface.blit(sym_surf, sym_surf.get_rect(center=rect.center))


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
    sliders = []
    arm_gap = 185 if len(arms) >= 3 else 230
    for i, arm in enumerate(arms):
        color = ARM_COLORS[i % len(ARM_COLORS)]
        base_y = 42 + i * arm_gap
        sliders.append({"arm_idx": i, "param": "r", "slider": Slider(PANEL_X + 25, base_y, 290, 0.0, 170.0, arm["r"], f"Arm {i+1} Radius (r)", fine_step=1.0, accent_color=color)})
        sliders.append({"arm_idx": i, "param": "omega", "slider": Slider(PANEL_X + 25, base_y + 46, 290, -9.0, 9.0, arm["omega"], f"Arm {i+1} Speed (w)", step=1.0, accent_color=color)})
        sliders.append({"arm_idx": i, "param": "phi", "slider": Slider(PANEL_X + 25, base_y + 92, 290, 0.0, 2 * math.pi, arm["phi"], f"Arm {i+1} Phase (phi)", step=round(math.pi / 4, 2), accent_color=color)})
    return sliders
