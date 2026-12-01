import copy
import pygame
from config import ARM_COLORS, CANVAS_CENTER, CLEAR_THRESHOLD, HEIGHT, PANEL_X, WIDTH
from math_engine import calculate_points, calculate_similarity, get_period, sample_full_orbit, to_screen
from stages import STAGES, evaluate_rank
from ui import Button, create_arm_sliders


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
    pygame.display.set_caption("Epicycle Tracer - Master Edition")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("menlo", 13)
    title_font = pygame.font.SysFont("menlo", 19, bold=True)
    rank_font = pygame.font.SysFont("menlo", 22, bold=True)

    stage_idx = 0
    stage, player_arms, target_orbit, target_screen_pts, sliders, similarity = setup_stage(stage_idx)
    next_button = Button(PANEL_X + 25, HEIGHT - 60, 280, 42, "NEXT STAGE >>")

    t, trail, paused, moves, elapsed_time, cleared_record = 0.0, [], False, 0, 0.0, None

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        is_cleared = similarity >= CLEAR_THRESHOLD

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

        # 背景・パネル描画
        screen.fill((18, 20, 28))
        pygame.draw.rect(screen, (28, 31, 42), (PANEL_X, 0, WIDTH - PANEL_X, HEIGHT))
        pygame.draw.line(screen, (60, 65, 80), (PANEL_X, 0), (PANEL_X, HEIGHT), 2)

        # お題の軌跡
        for idx, pt in enumerate(target_screen_pts):
            if idx % 2 == 0:
                pygame.draw.circle(screen, (110, 115, 140), pt, 2)

        # プレイヤーの軌跡・アーム描画
        screen_points = [to_screen(z, *CANVAS_CENTER) for z in calculate_points(player_arms, t)]
        trail.append(screen_points[-1])
        if len(trail) > 1500:
            trail.pop(0)
        if len(trail) > 1:
            pygame.draw.lines(screen, (255, 215, 0) if is_cleared else (0, 255, 200), False, trail, 3 if is_cleared else 2)

        for i, arm in enumerate(player_arms):
            start_pos, end_pos = screen_points[i], screen_points[i + 1]
            if int(arm["r"]) > 0:
                pygame.draw.circle(screen, (55, 60, 80), start_pos, int(arm["r"]), 1)
            pygame.draw.line(screen, ARM_COLORS[i % len(ARM_COLORS)], start_pos, end_pos, 2)
            pygame.draw.circle(screen, (255, 255, 255), end_pos, 3)

        # HUD（テキスト・スコア・スライダー）描画
        screen.blit(title_font.render(stage["title"], True, (240, 240, 250)), (25, 20))
        screen.blit(font.render(f"Hint: {stage['hint']}", True, (150, 160, 180)), (25, 48))
        disp_m = cleared_record[0] if cleared_record else moves
        disp_t = cleared_record[1] if cleared_record else elapsed_time
        screen.blit(font.render(f"Moves: {disp_m} (Par {stage['par_moves']})  |  Time: {disp_t:.1f}s (Par {stage['par_time']:.0f}s)  |  T: {get_period(player_arms):.2f}", True, (140, 200, 230)), (25, 72))
        screen.blit(title_font.render(f"MATCH: {similarity:.1f}%", True, (255, 215, 0) if is_cleared else (0, 255, 200)), (25, HEIGHT - 48))

        if cleared_record:
            screen.blit(rank_font.render(cleared_record[2], True, cleared_record[3]), (210, HEIGHT - 50))
            next_button.draw(screen, font)

        for item in sliders:
            item["slider"].draw(screen, font)

        pygame.display.flip()
        if not paused:
            t += 0.02

    pygame.quit()


if __name__ == "__main__":
    main()
