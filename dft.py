import cmath
import math


def screen_to_complex(points: list[tuple[int, int]], center_x: int, center_y: int) -> list[complex]:
    return [complex(x - center_x, center_y - y) for x, y in points]


def resample_points(z_points: list[complex], num_samples: int = 128) -> list[complex]:
    """描いた位置を保ったまま、等間隔の num_samples 個の点にリサンプリングする"""
    if len(z_points) < 2:
        return z_points

    n = len(z_points)
    resampled = []
    for i in range(num_samples):
        pos = (i / num_samples) * n
        idx = int(pos)
        frac = pos - idx
        z1 = z_points[idx % n]
        z2 = z_points[(idx + 1) % n]
        resampled.append(z1 + (z2 - z1) * frac)

    return resampled


def compute_dft_arms(screen_points: list[tuple[int, int]], center_x: int, center_y: int, num_arms: int = 20) -> list[dict]:
    """描いた座標そのものを再現するDFTアームリストを返す（k=0の重心オフセットを含む）"""
    raw_z = screen_to_complex(screen_points, center_x, center_y)
    z_samples = resample_points(raw_z, num_samples=128)
    N = len(z_samples)
    if N == 0:
        return []

    dc_arm = None
    rotating_arms = []
    half = N // 2

    for k in range(-half, half):
        c_k = sum(
            z_samples[n] * cmath.exp(-1j * 2 * math.pi * k * n / N)
            for n in range(N)
        ) / N

        arm_data = {
            "r": abs(c_k),
            "omega": float(k),
            "phi": cmath.phase(c_k),
        }
        if k == 0:
            dc_arm = arm_data  # 図形の中心位置へ移動する静止アーム
        else:
            rotating_arms.append(arm_data)

    # 回転アームを半径が大きい順に並べ替え、先頭に中心移動アーム(dc_arm)を置く
    rotating_arms.sort(key=lambda arm: arm["r"], reverse=True)
    result = [dc_arm] + rotating_arms if dc_arm else rotating_arms
    return result[: num_arms + 1]
