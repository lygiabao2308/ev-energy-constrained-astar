from __future__ import annotations

import math
from typing import Callable

from src.map_generator import GeneratedMap


def euclidean_time_heuristic(
    gmap: GeneratedMap,
    speed_units_per_min: float,
) -> Callable[[int], float]:
    """Trả về hàm h(u) ước lượng thời gian di chuyển còn lại từ nút u đến goal_node."""
    if speed_units_per_min <= 0:
        raise ValueError("speed_units_per_min phải > 0.")

    goal = gmap.nodes[gmap.goal_node]

    def h(node_id: int) -> float:
        curr = gmap.nodes[node_id]
        dist = math.hypot(goal.x - curr.x, goal.y - curr.y)
        return dist / speed_units_per_min

    return h