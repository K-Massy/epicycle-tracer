import pygame
from config import ARM_COLORS, HEIGHT, PANEL_X


def draw_neon_trail(surface: pygame.Surface, trail: list[tuple[int, int]], is_cleared: bool):
    """グラデーションと発光（グロー）効果付きの軌跡を描画する"""
    n = len(trail)
    if n < 2:
        return

    # 発光用の半透明レイヤーを作成
    glow_layer = pygame.Surface((PANEL_X, HEIGHT), pygame.SRCALPHA)

    # ベースカラー（クリア時はゴールド、通常時はエメラルドシアン）
    base_r, base_g, base_b = (255, 215, 0) if is_cleared else (0, 255, 200)

    # 軌跡を区間ごとに分割してグラデーション描画（負荷を抑えるため10点ずつまとめて描画）
    chunk_size = 10
    for i in range(0, n - 1, chunk_size):
        segment = trail[i : i + chunk_size + 1]
        if len(segment) < 2:
            continue

        # 古い軌跡ほど暗く・細く、最新の軌跡ほど明るく・太くする（ratio: 0.2 -> 1.0）
        ratio = 0.2 + 0.8 * (i / n)
        alpha = int(220 * ratio)
        glow_alpha = int(55 * ratio)

        # 外側の柔らかい光（太い半透明線）
        pygame.draw.lines(glow_layer, (base_r, base_g, base_b, glow_alpha), False, segment, 7)
        # 中心の明るい芯（細い線）
        core_color = (
            min(255, int(base_r * ratio + 60 * ratio)),
            min(255, int(base_g * ratio + 60 * ratio)),
            min(255, int(base_b * ratio + 60 * ratio)),
            alpha,
        )
        pygame.draw.lines(glow_layer, core_color, False, segment, 2)

    surface.blit(glow_layer, (0, 0))

    # ペンの先端に光るスパーク（輝点）を描画
    tip = trail[-1]
    pygame.draw.circle(surface, (base_r, base_g, base_b), tip, 5)
    pygame.draw.circle(surface, (255, 255, 255), tip, 2)


def draw_arms(surface: pygame.Surface, player_arms: list[dict], screen_points: list[tuple[int, int]]):
    """回転するガイド円とアームを描画する"""
    for i, arm in enumerate(player_arms):
        start_pos, end_pos = screen_points[i], screen_points[i + 1]
        radius = int(arm["r"])
        if radius > 0:
            pygame.draw.circle(surface, (50, 56, 75), start_pos, radius, 1)
        pygame.draw.line(surface, ARM_COLORS[i % len(ARM_COLORS)], start_pos, end_pos, 2)
        pygame.draw.circle(surface, (255, 255, 255), end_pos, 3)
