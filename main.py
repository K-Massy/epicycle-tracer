import copy
import pygame
from config import ARM_COLORS, CANVAS_CENTER, CLEAR_THRESHOLD, HEIGHT, PANEL_X, WIDTH
from dft import compute_dft_arms
from math_engine import calculate_points, calculate_similarity, get_period, sample_full_orbit, to_screen
from stages import STAGES, evaluate_rank
from ui import Button, Slider, create_arm_sliders


def setup_stage(stage_idx: int):
    stage = STAGES[stage_idx % len(STAGES)]
    player_arms = copy.deepcopy(stage["initial"])
    target_orbit = sample_full_orbit(stage["target"], num_samples=300)
    target_screen_pts = [to_screen(z, *CANVAS_CENTER) for z in target_orbit]
    sliders = create_arm_sliders(player_arms)
    similarity = calculate_similarity(target_orbit, sample_full_orbit(player_arms, num_samples=300))
    return stage, player_arms, target_orbit, target_screen_pts, sliders, similarity


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Epicycle Tracer - Puzzle & DFT Visualizer")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("menlo", 13)
    title_font = pygame.font.SysFont("menlo", 19, bold=True)
    rank_font = pygame.font.SysFont("menlo", 22, bold=True)

    # モード管理 ("PUZZLE" または "DRAW")
    mode = "PUZZLE"
    mode_btn = Button(PANEL_X + 25, 12, 280, 32, "MODE: PUZZLE (Click for DRAW)")

    # パズルモード用変数
    stage_idx = 0
    stage, player_arms, target_orbit, target_screen_pts, sliders, similarity = setup_stage(stage_idx)
    next_button = Button(PANEL_X + 25, HEIGHT - 60, 280, 42, "NEXT STAGE >>")
    moves, elapsed_time, cleared_record = 0, 0.0, None

    # お絵描き（DFT）モード用変数
    is_drawing = False
    raw_strokes = []       # マウスで描いた生の座標リスト
    dft_all_arms = []      # DFTで計算された全アーム（最大40本）
    dft_arm_slider = Slider(PANEL_X + 25, 95, 280, 1.0, 40.0, 20.0, "DFT Arms Count", step=1.0)
    clear_draw_btn = Button(PANEL_X + 25, 150, 280, 36, "CLEAR CANVAS")

    t, trail, paused = 0.0, [], False

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        is_cleared = (mode == "PUZZLE") and (similarity >= CLEAR_THRESHOLD)

        if mode == "PUZZLE":
            if is_cleared and cleared_record is None:
                cleared_record = (moves, elapsed_time, *evaluate_rank(moves, elapsed_time, stage["par_moves"], stage["par_time"]))
            elif not is_cleared:
                cleared_record = None
                if not paused:
                    elapsed_time += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_RIGHT and paused:
                    t += 0.02

            # モード切り替えボタン
            if mode_btn.handle_event(event):
                mode = "DRAW" if mode == "PUZZLE" else "PUZZLE"
                mode_btn.text = f"MODE: {mode} (Click to Switch)"
                t, trail = 0.0, []
                if mode == "PUZZLE":
                    stage, player_arms, target_orbit, target_screen_pts, sliders, similarity = setup_stage(stage_idx)
                    moves, elapsed_time, cleared_record = 0, 0.0, None

            if mode == "PUZZLE":
                if is_cleared and next_button.handle_event(event):
                    stage_idx += 1
                    stage, player_arms, target_orbit, target_screen_pts, sliders, similarity = setup_stage(stage_idx)
                    t, trail, moves, elapsed_time, cleared_record = 0.0, [], 0, 0.0, None

                for item in sliders:
                    status = item["slider"].handle_event(event)
                    if status in ("started", "changed"):
                        if status == "started":
                            moves += 1
                        player_arms[item["arm_idx"]][item["param"]] = item["slider"].val
                        t, trail = 0.0, []
                        similarity = calculate_similarity(target_orbit, sample_full_orbit(player_arms, num_samples=300))

            elif mode == "DRAW":
                # キャンバスクリアボタン
                if clear_draw_btn.handle_event(event):
                    raw_strokes.clear()
                    dft_all_arms.clear()
                    trail.clear()

                # アーム本数スライダー変更時は軌跡だけリセットして再描画
                if dft_arm_slider.handle_event(event) in ("started", "changed"):
                    t, trail = 0.0, []

                # 左側キャンバス上でのマウスドラッグお絵描き処理
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and event.pos[0] < PANEL_X:
                    is_drawing = True
                    raw_strokes = [event.pos]
                    dft_all_arms.clear()
                    trail.clear()
                elif event.type == pygame.MOUSEMOTION and is_drawing:
                    if event.pos[0] < PANEL_X:
                        raw_strokes.append(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and is_drawing:
                    is_drawing = False
                    if len(raw_strokes) >= 5:
                        # 描き終えた瞬間にDFTを実行して最大40本のアームを抽出
                        dft_all_arms = compute_dft_arms(raw_strokes, *CANVAS_CENTER, num_arms=40)
                        t, trail = 0.0, []

        # --- 描画処理 ---
        screen.fill((18, 20, 28))
        pygame.draw.rect(screen, (28, 31, 42), (PANEL_X, 0, WIDTH - PANEL_X, HEIGHT))
        pygame.draw.line(screen, (60, 65, 80), (PANEL_X, 0), (PANEL_X, HEIGHT), 2)
        mode_btn.draw(screen, font)

        if mode == "PUZZLE":
            # お題の軌跡
            for idx, pt in enumerate(target_screen_pts):
                if idx % 2 == 0:
                    pygame.draw.circle(screen, (110, 115, 140), pt, 2)

            active_arms = player_arms
            # スライダーのY座標をモードボタンの分だけ少し下げて描画（初期化時に反映済みならそのまま）
            for item in sliders:
                item["slider"].draw(screen, font)

            # HUD表示
            screen.blit(title_font.render(stage["title"], True, (240, 240, 250)), (25, 20))
            screen.blit(font.render(f"Hint: {stage['hint']}", True, (150, 160, 180)), (25, 48))
            disp_m = cleared_record[0] if cleared_record else moves
            disp_t = cleared_record[1] if cleared_record else elapsed_time
            screen.blit(font.render(f"Moves: {disp_m} (Par {stage['par_moves']})  |  Time: {disp_t:.1f}s  |  T: {get_period(player_arms):.2f}", True, (140, 200, 230)), (25, 72))
            screen.blit(title_font.render(f"MATCH: {similarity:.1f}%", True, (255, 215, 0) if is_cleared else (0, 255, 200)), (25, HEIGHT - 48))

            if cleared_record:
                screen.blit(rank_font.render(cleared_record[2], True, cleared_record[3]), (210, HEIGHT - 50))
                next_button.draw(screen, font)

        elif mode == "DRAW":
            dft_arm_slider.draw(screen, font)
            clear_draw_btn.draw(screen, font)

            # 手書きの元の線（下絵）を薄いグレーで表示
            if len(raw_strokes) > 1:
                pygame.draw.lines(screen, (85, 95, 115), is_drawing is False, raw_strokes, 2)

            num_use = int(dft_arm_slider.val)
            active_arms = dft_all_arms[:num_use] if not is_drawing else []

            screen.blit(title_font.render("FREE DRAW MODE (DFT Visualizer)", True, (240, 240, 250)), (25, 20))
            screen.blit(font.render("Drag on the left canvas to draw a closed shape!", True, (150, 160, 180)), (25, 48))
            if active_arms:
                screen.blit(font.render(f"Reconstructing with {len(active_arms)} Epicycles", True, (0, 255, 200)), (25, 72))

        # 共通：アクティブなアームと軌跡の描画
        # main.py の下側：軌跡の長さ制限とスピード調整
        if active_arms:
            screen_points = [to_screen(z, *CANVAS_CENTER) for z in calculate_points(active_arms, t)]
            trail.append(screen_points[-1])
            # DRAWモードでは約1周分（205点）で古い線を消すことで動きを見やすくする
            max_trail = 205 if mode == "DRAW" else 1500
            if len(trail) > max_trail:
                trail.pop(0)
            if len(trail) > 1:
                pygame.draw.lines(screen, (255, 215, 0) if is_cleared else (0, 255, 200), False, trail, 2)

            for i, arm in enumerate(active_arms):
                start_pos, end_pos = screen_points[i], screen_points[i + 1]
                if int(arm["r"]) > 0:
                    pygame.draw.circle(screen, (55, 60, 80), start_pos, int(arm["r"]), 1)
                pygame.draw.line(screen, ARM_COLORS[i % len(ARM_COLORS)], start_pos, end_pos, 1 if mode == "DRAW" else 2)
                if mode == "PUZZLE":
                    pygame.draw.circle(screen, (255, 255, 255), end_pos, 3)

        pygame.display.flip()
        if not paused:
            t += 0.03 if mode == "DRAW" else 0.02

    pygame.quit()


if __name__ == "__main__":
    main()
