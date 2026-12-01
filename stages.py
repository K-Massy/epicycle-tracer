import math

STAGES = [
    {
        "title": "STAGE 1: 4-Leaf Clover [2 Arms]",
        "hint": "Adjust Arm 2 Speed (w) and Radius (r).",
        "par_moves": 3,
        "par_time": 15.0,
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
        "title": "STAGE 2: Starburst [2 Arms]",
        "hint": "High negative speed creates sharp inward spikes.",
        "par_moves": 4,
        "par_time": 20.0,
        "target": [
            {"r": 115.0, "omega": 1.0, "phi": 0.0},
            {"r": 65.0, "omega": -5.0, "phi": math.pi},
        ],
        "initial": [
            {"r": 140.0, "omega": 2.0, "phi": 0.0},
            {"r": 25.0, "omega": -1.0, "phi": 0.0},
        ],
    },
    {
        "title": "STAGE 3: Triple Loop Flower [3 Arms]",
        "hint": "3rd Arm adds fine petals! Try w = 7 on Arm 3.",
        "par_moves": 5,
        "par_time": 30.0,
        "target": [
            {"r": 110.0, "omega": 1.0, "phi": 0.0},
            {"r": 55.0, "omega": -2.0, "phi": 0.0},
            {"r": 25.0, "omega": 7.0, "phi": 0.0},
        ],
        "initial": [
            {"r": 110.0, "omega": 1.0, "phi": 0.0},
            {"r": 55.0, "omega": -2.0, "phi": 0.0},
            {"r": 10.0, "omega": 1.0, "phi": 0.0},
        ],
    },
    {
        "title": "STAGE 4: Geometric Gear [3 Arms]",
        "hint": "Combine opposite rotations: w = 1, -3, and 5.",
        "par_moves": 6,
        "par_time": 40.0,
        "target": [
            {"r": 120.0, "omega": 1.0, "phi": 0.0},
            {"r": 45.0, "omega": -3.0, "phi": math.pi / 2},
            {"r": 30.0, "omega": 5.0, "phi": 0.0},
        ],
        "initial": [
            {"r": 100.0, "omega": 1.0, "phi": 0.0},
            {"r": 60.0, "omega": -2.0, "phi": 0.0},
            {"r": 40.0, "omega": 2.0, "phi": 0.0},
        ],
    },
    {
        "title": "STAGE 5: Master Mandala [3 Arms]",
        "hint": "Final Challenge! Match all 3 radii, speeds & phases.",
        "par_moves": 8,
        "par_time": 60.0,
        "target": [
            {"r": 105.0, "omega": 2.0, "phi": 0.0},
            {"r": 60.0, "omega": -3.0, "phi": math.pi / 4},
            {"r": 35.0, "omega": 8.0, "phi": math.pi},
        ],
        "initial": [
            {"r": 80.0, "omega": 1.0, "phi": 0.0},
            {"r": 80.0, "omega": -1.0, "phi": 0.0},
            {"r": 20.0, "omega": 3.0, "phi": 0.0},
        ],
    },
]


def evaluate_rank(moves: int, elapsed_time: float, par_moves: int, par_time: float) -> tuple[str, tuple[int, int, int]]:
    """手数とクリアタイムからランク（S / A / B）と表示色を判定する"""
    if moves <= par_moves and elapsed_time <= par_time:
        return "RANK S (GENIUS!)", (255, 215, 0)
    elif moves <= par_moves + 4 and elapsed_time <= par_time * 1.8:
        return "RANK A (GREAT!)", (0, 255, 200)
    else:
        return "RANK B (CLEARED)", (130, 190, 255)
