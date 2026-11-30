import copy
import math
import pygame
from math_engine import (
    calculate_points,
    calculate_similarity,
    get_period,
    sample_full_orbit,
    to_screen,
)
from ui import Button, Slider

WIDTH, HEIGHT = 1000, 650
CANVAS_CENTER = (350, HEIGHT // 2)
PANEL_X = 700
CLEAR_THRESHOLD = 95.0  # 一致率95%以上でクリア

# ステージ定義（target: お題の正解パラメータ, initial: プレイヤーの初期状態）
STAGES = [
    {
        "title": "STAGE 1: 4-Leaf Clover",
        "hint": "Adjust Arm 2 Speed (w) and Radius (r)!",
        "target": [
            {"r": 120.0, "omega": 1.0, "phi": 0.0},
            {"r": 60.0, "omega": -3.0, "phi": 0.0},
        ],
        "initial": [
            {"r": 120.0, "omega": 1.0, "phi": 0.0},
            {"r": 30.0, "omega": 2.0, "phi": 0.0},
        ],
    },
    {
        "title": "STAGE 2: Rounded Triangle",
        "hint": "Try negative speed on Arm 2 & match Phase!",
        "target": [
            {"r": 130.0, "omega": 1.0, "phi": 0.0},
            {"r": 45.0, "omega": -2.0, "phi": math.pi / 2},
        ],
        "initial": [
            {"r": 90.0, "omega": 1.0, "phi": 0.0},
            {"r": 80.0, "omega": 1.0, "phi": 0.0},
        ],
    },
    {
        "title": "STAGE 3: Starburst",
        "hint": "Combine high speed (w = -5 or 6) with Arm 1!",
        "target": [
            {"r": 110.0, "omega": 1.0, "phi": 0.0},
            {"r": 65.0, "omega": -5.0, "phi": math.pi},
        ],
        "initial": [
            {"r": 140.0, "omega": 2.0, "phi": 0.0},
            {"r": 25.0, "omega": -1.0, "phi": 0.0},
        ],
    },
]


def setup_stage(stage_idx: int):
    """指定ステージのデータを読み込み、お題の軌跡とUIスライダーを初期化する"""
    stage = STAGES[stage_idx % len(STAGES)]
    player_arms = copy.deepcopy(stage["initial"])
    target_orbit = sample_full_orbit(stage["target"], num_samples=240)
    target_screen_pts = [to_screen(z, *CANVAS_CENTER) for z in target_orbit]

    sliders = []
    y_offset = 65
    for i, arm in enumerate(player_arms):
        sliders.append({
            "arm_idx": i,
            "param": "r",
            "slider": Slider(PANEL_X + 30, y_offset, 230, 0.0, 180.0, arm["r"], f"Arm {i+1} Radius (r)"),
        })
        y_offset += 52
        sliders.append({
            "arm_idx": i,
            "param": "omega",
            "slider": Slider(PANEL_X + 30, y_offset, 230, -8.0, 8.0, arm["omega"], f"Arm {i+1} Speed (w)", step=1.0),
        })
        y_offset += 52
        sliders.append({
            "arm_idx": i,
            "param": "phi",
            "slider": Slider(PANEL_X + 30, y_offset, 230, 0.0, 2 * math.pi, arm["phi"], f"Arm {i+1} Phase (phi)", step=round(math.pi / 4, 2)),
        })
        y_offset += 70

    # 初期状態での一致率を計算
    player_orbit = sample_full_orbit(player_arms, num_samples=240)
    similarity = calculate_similarity(target_orbit, player_orbit)

    return stage, player_arms, target_orbit, target_screen_pts, sliders, similarity


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Epicycle Tracer - Puzzle Mode")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("menlo", 14)
    title_font = pygame.font.SysFont("menlo", 20, bold=True)

    stage_idx = 0
    stage, player_arms, target_orbit, target_screen_pts, sliders, similarity = setup_stage(stage_idx)
    next_button = Button(PANEL_X + 30, HEIGHT - 70, 230, 42, "NEXT STAGE >>")

    t = 0.0
    trail = []
    paused = False

    running = True
    while running:
        is_cleared = similarity >= CLEAR_THRESHOLD

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # スペースキーで一時停止 / 右矢印でコマ送り（デバッグ用）
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_RIGHT and paused:
                    t += 0.02

            # クリア時は「NEXT STAGE」ボタンを有効化
            if is_cleared and next_button.handle_event(event):
                stage_idx += 1
                stage, player_arms, target_orbit, target_screen_pts, sliders, similarity = setup_stage(stage_idx)
                trail.clear()
                t = 0.0

            # スライダーのドラッグ操作
            for item in sliders:
                if item["slider"].handle_event(event):
                    player_arms[item["arm_idx"]][item["param"]] = item["slider"].val
                    trail.clear()
                    t = 0.0
                    # パラメータ変更時に1周分をサンプリングしてお題との一致率を再計算
                    player_orbit = sample_full_orbit(player_arms, num_samples=240)
                    similarity = calculate_similarity(target_orbit, player_orbit)

        # 1. 背景とUIパネル
        screen.fill((18, 20, 28))
        pygame.draw.rect(screen, (28, 31, 42), (PANEL_X, 0, WIDTH - PANEL_X, HEIGHT))
        pygame.draw.line(screen, (60, 65, 80), (PANEL_X, 0), (PANEL_X, HEIGHT), 2)

        # 2. お題（ターゲット図形）を破線（点群）で描画
        for idx, pt in enumerate(target_screen_pts):
            if idx % 2 == 0:  # 1つ飛ばしで描画して破線風に見せる
                pygame.draw.circle(screen, (110, 115, 140), pt, 2)

        # 3. プレイヤーのエピサイクル座標計算と軌跡描画
        z_points = calculate_points(player_arms, t)
        screen_points = [to_screen(z, *CANVAS_CENTER) for z in z_points]

        trail.append(screen_points[-1])
        if len(trail) > 1200:
            trail.pop(0)
        if len(trail) > 1:
            trail_color = (255, 215, 0) if is_cleared else (0, 255, 200)
            pygame.draw.lines(screen, trail_color, False, trail, 3 if is_cleared else 2)

        # 4. 回転する円とアームの描画
        for i, arm in enumerate(player_arms):
            start_pos = screen_points[i]
            end_pos = screen_points[i + 1]
            radius = int(arm["r"])
            if radius > 0:
                pygame.draw.circle(screen, (55, 60, 80), start_pos, radius, 1)
            pygame.draw.line(screen, (200, 205, 215), start_pos, end_pos, 2)
            pygame.draw.circle(screen, (255, 95, 115), end_pos, 4)

        # 5. キャンバス左上のステージ情報・一致率・周期 T の表示
        period = get_period(player_arms)
        screen.blit(title_font.render(stage["title"], True, (240, 240, 250)), (25, 20))
        screen.blit(font.render(f"Hint: {stage['hint']}", True, (150, 160, 180)), (25, 50))
        screen.blit(font.render(f"Period (T): {period:.2f} rad", True, (130, 190, 220)), (25, 75))

        # 一致率（Match Rate）メーター
        match_color = (255, 215, 0) if is_cleared else (0, 255, 200)
        match_text = title_font.render(f"MATCH: {similarity:.1f}%", True, match_color)
        screen.blit(match_text, (25, HEIGHT - 50))

        if is_cleared:
            clear_banner = title_font.render("★ STAGE CLEAR! ★", True, (255, 215, 0))
            screen.blit(clear_banner, (230, HEIGHT - 50))
            next_button.draw(screen, font)

        # 6. 右側パネルのスライダー描画
        for item in sliders:
            item["slider"].draw(screen, font)

        pygame.display.flip()
        if not paused:
            t += 0.02
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
