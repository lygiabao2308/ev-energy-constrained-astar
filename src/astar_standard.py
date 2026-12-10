from __future__ import annotations

import heapq
import time
from typing import Dict, List, Optional, Tuple

from src.heuristics import euclidean_time_heuristic
from src.map_generator import GeneratedMap
from src.models import RouteResult, VehicleSpec


def _evaluate_energy_along_path(
    gmap: GeneratedMap,
    path: List[int],
    vehicle: VehicleSpec,
) -> Tuple[bool, float, float, Optional[str]]:
    """Kiểm tra tính khả thi năng lượng của lộ trình khi không sạc giữa đường."""
    energy = vehicle.initial_energy
    total_consumed = 0.0

    for idx in range(len(path) - 1):
        u, v = path[idx], path[idx + 1]
        edge = next((e for e in gmap.get_neighbors(u) if e.v == v), None)
        if edge is None:
            return False, total_consumed, energy, f"Không tồn tại cạnh {u} -> {v}."
        if energy + 1e-9 < edge.energy_cost:
            return (
                False,
                total_consumed,
                energy,
                f"Hết năng lượng trên cung {u} -> {v} (cần {edge.energy_cost:.2f}, còn {energy:.2f}).",
            )
        energy -= edge.energy_cost
        total_consumed += edge.energy_cost

    return True, total_consumed, energy, None


def run_astar_standard(
    gmap: GeneratedMap,
    vehicle: VehicleSpec,
    speed_units_per_min: float = 4.0,
) -> RouteResult:
    """Chạy A* thông thường (chỉ xét travel_time, bỏ qua ràng buộc năng lượng)."""
    start_perf = time.perf_counter()
    h_func = euclidean_time_heuristic(gmap, speed_units_per_min)

    start = gmap.start_node
    goal = gmap.goal_node

    open_heap: List[Tuple[float, float, int]] = [(h_func(start), 0.0, start)]
    came_from: Dict[int, Optional[int]] = {start: None}
    g_score: Dict[int, float] = {start: 0.0}
    closed_set: set[int] = set()
    expanded_nodes = 0

    while open_heap:
        _, current_g, current = heapq.heappop(open_heap)
        if current in closed_set:
            continue
        closed_set.add(current)
        expanded_nodes += 1

        if current == goal:
            path: List[int] = []
            node: Optional[int] = goal
            while node is not None:
                path.append(node)
                node = came_from[node]
            path.reverse()

            feasible, consumed, remaining, reason = _evaluate_energy_along_path(gmap, path, vehicle)
            elapsed_ms = (time.perf_counter() - start_perf) * 1000.0
            return RouteResult(
                algorithm="astar_standard",
                scenario_name=vehicle.scenario_name,
                found=True,
                is_energy_feasible=feasible,
                path=path,
                total_time=round(current_g, 2),
                travel_time=round(current_g, 2),
                charging_time=0.0,
                energy_consumed=round(consumed, 2),
                remaining_energy=round(remaining, 2),
                charging_events=[],
                expanded_nodes=expanded_nodes,
                runtime_ms=round(elapsed_ms, 3),
                failure_reason=reason,
            )

        for edge in gmap.get_neighbors(current):
            nxt = edge.v
            if nxt in closed_set:
                continue
            tentative_g = current_g + edge.travel_time
            if tentative_g < g_score.get(nxt, float("inf")):
                g_score[nxt] = tentative_g
                came_from[nxt] = current
                f_val = tentative_g + h_func(nxt)
                heapq.heappush(open_heap, (f_val, tentative_g, nxt))

    elapsed_ms = (time.perf_counter() - start_perf) * 1000.0
    return RouteResult(
        algorithm="astar_standard",
        scenario_name=vehicle.scenario_name,
        found=False,
        is_energy_feasible=False,
        expanded_nodes=expanded_nodes,
        runtime_ms=round(elapsed_ms, 3),
        failure_reason="Không tìm thấy đường đi trong đồ thị.",
    )