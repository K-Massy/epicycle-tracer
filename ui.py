import pygame


class Slider:
    # （※前回の Slider クラスはそのまま残してください）
    def __init__(
            self,
            x: int,
            y: int,
            width: int,
            min_val: float,
            max_val: float,
            initial_val: float,
            label: str,
            step: float = 0.0,
    ):
        self.rect = pygame.Rect(x, y, width, 6)
        self.min_val = min_val
        self.max_val = max_val
        self.val = initial_val
        self.label = label
        self.step = step
        self.dragging = False
        self.knob_radius = 9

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

    def handle_event(self, event: pygame.event.Event) -> bool:
        changed = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            knob_x = self._val_to_x()
            knob_y = self.rect.centery
            hit_area = self.rect.inflate(20, 24)
            if (
                    hit_area.collidepoint(event.pos)
                    or (event.pos[0] - knob_x) ** 2 + (event.pos[1] - knob_y) ** 2
                    <= (self.knob_radius + 5) ** 2
            ):
                self.dragging = True
                new_val = self._x_to_val(event.pos[0])
                if new_val != self.val:
                    self.val = new_val
                    changed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            new_val = self._x_to_val(event.pos[0])
            if new_val != self.val:
                self.val = new_val
                changed = True
        return changed

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        text_surf = font.render(f"{self.label}: {self.val:.2f}", True, (220, 220, 230))
        surface.blit(text_surf, (self.rect.x, self.rect.y - 24))
        pygame.draw.rect(surface, (80, 85, 100), self.rect, border_radius=3)
        knob_x = self._val_to_x()
        active_rect = pygame.Rect(self.rect.x, self.rect.y, knob_x - self.rect.x, self.rect.height)
        pygame.draw.rect(surface, (0, 200, 180), active_rect, border_radius=3)
        color = (255, 255, 255) if self.dragging else (0, 255, 210)
        pygame.draw.circle(surface, color, (knob_x, self.rect.centery), self.knob_radius)


class Button:
    """クリック可能なUIボタン"""
    def __init__(self, x: int, y: int, width: int, height: int, text: str):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font):
        bg_color = (0, 220, 180) if self.hovered else (0, 180, 150)
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
        text_surf = font.render(self.text, True, (15, 20, 25))
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
