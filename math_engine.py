import cmath
import math
from functools import reduce


def calculate_points(arms: list[dict], t: float) -> list[complex]:
    """時間 t における各アームの先端（関節）の複素数座標リストを返す"""
    points = [0j]
    current_z = 0j
    for arm in arms:
        angle = arm["omega"] * t + arm["phi"]
        current_z += cmath.rect(arm["r"], angle)
        points.append(current_z)
    return points


def to_screen(z: complex, center_x: int, center_y: int) -> tuple[int, int]:
    """複素平面の座標をPygameのスクリーン座標に変換する"""
    return (int(center_x + z.real), int(center_y - z.imag))


def get_period(arms: list[dict]) -> float:
    """
    すべてのアームが同時に初期位置に戻る最小の周期 T を計算する。
    T = 2π / gcd(|ω1|, |ω2|, ...)
    """
    omegas = [int(abs(round(arm["omega"]))) for arm in arms if round(arm["omega"]) != 0]
    if not omegas:
        return 2 * math.pi
    common_divisor = reduce(math.gcd, omegas)
    return (2 * math.pi) / common_divisor


def sample_full_orbit(arms: list[dict], num_samples: int = 240) -> list[complex]:
    """周期 T に基づき、1周分の軌跡の点群（先端座標のみ）を一括生成する"""
    period = get_period(arms)
    orbit = []
    for i in range(num_samples):
        t = (period * i) / num_samples
        z_tip = calculate_points(arms, t)[-1]
        orbit.append(z_tip)
    return orbit


def calculate_similarity(target_orbit: list[complex], player_orbit: list[complex]) -> float:
    """
    お題の軌跡とプレイヤーの軌跡の一致率（0.0 〜 100.0%）を計算する。
    双方向の平均最近傍距離（Chamfer距離ベース）を使用。
    """
    if not target_orbit or not player_orbit:
        return 0.0

    # お題の各点から最も近いプレイヤーの点までの距離の平均
    dist_t_to_p = sum(min(abs(tz - pz) for pz in player_orbit) for tz in target_orbit) / len(target_orbit)
    # プレイヤーの各点から最も近いお題の点までの距離の平均（余計なループを描いていないかチェック）
    dist_p_to_t = sum(min(abs(pz - tz) for tz in target_orbit) for pz in player_orbit) / len(player_orbit)

    avg_error = (dist_t_to_p + dist_p_to_t) / 2.0

    # 平均誤差が 0px なら 100%、45px 以上離れると 0% になるようスケーリング
    max_tolerance = 45.0
    score = max(0.0, 100.0 * (1.0 - avg_error / max_tolerance))
    return score
