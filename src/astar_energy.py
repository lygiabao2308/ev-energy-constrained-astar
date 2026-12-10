from __future__ import annotations

import heapq
import time
from typing import Dict, List, Optional, Tuple

from src.heuristics import euclidean_time_heuristic
from src.map_generator import GeneratedMap
from src.models import ChargingEvent, RouteResult, VehicleSpec


def _build_charge_targets(
    gmap: GeneratedMap,
    node_id: int,
    current_energy: float,
    max_energy: float,
) -> List[float]:
    """Sinh các mức năng lượng mục tiêu sau khi sạc tại trạm (luôn giữ >= current_energy)."""
    node = gmap.nodes[node_id]
    if not node.is_charging_station or max_energy <= current_energy + 1e-9:
        return [current_energy]

    candidates = {round(current_energy, 4), round(max_energy, 4)}

    # Thêm các mốc trung gian (25%, 50%, 75% dung lượng pin) nếu lớn hơn năng lượng hiện tại
    for frac in (0.25, 0.5, 0.75):
        val = round(max_energy * frac, 4)
        if val > current_energy + 1e-6 and val < max_energy - 1e-6:
            candidates.add(val)

    # Thêm mốc năng lượng vừa đủ để đi thẳng tới goal nếu tồn tại cạnh trực tiếp nhẹ pin
    goal_node = gmap.nodes[gmap.goal_node]
    for edge in gmap.get_neighbors(node_id):
        if edge.v == goal_node.node_id and edge.energy_cost <= max_energy + 1e-9:
            needed = round(min(max_energy, max(current_energy, edge.energy_cost + 1e-3)), 4)
            candidates.add(needed)

    return sorted(candidates)


def run_astar_energy(
    gmap: GeneratedMap,
    vehicle: VehicleSpec,
    speed_units_per_min: float = 4.0,
    energy_bucket_precision: float = 0.5,
) -> RouteResult:
    """Chạy A* mở rộng có ràng buộc năng lượng và tối ưu tổng thời gian (di chuyển + sạc)."""
    start_perf = time.perf_counter()
    h_func = euclidean_time_heuristic(gmap, speed_units_per_min)

    start = gmap.start_node
    goal = gmap.goal_node
    init_energy = vehicle.initial_energy

    # State key dùng cho dominance pruning: (node_id, bucketed_energy)
    def energy_bucket(val: float) -> int:
        return int(round(val / energy_bucket_precision))

    # Heap item: (f_score, g_score, seq_id, node_id, energy, path, events, travel_t, charge_t, consumed)
    seq = 0
    start_h = h_func(start)
    open_heap: List[Tuple[float, float, int, int, float, List[int], List[ChargingEvent], float, float, float]] = [
        (start_h, 0.0, seq, start, init_energy, [start], [], 0.0, 0.0, 0.0)
    ]

    # Lưu danh sách các cặp (bucket_energy, best_g) đã mở rộng tại mỗi node để cắt tỉa trạng thái bị chi phối
    visited_states: Dict[int, List[Tuple[int, float]]] = {start: []}
    expanded_nodes = 0

    def is_dominated(node_id: int, rem_energy: float, g_val: float) -> bool:
        b_curr = energy_bucket(rem_energy)
        for b_prev, g_prev in visited_states.get(node_id, []):
            if b_prev >= b_curr and g_prev <= g_val + 1e-9:
                return True
        return False

    def record_visited(node_id: int, rem_energy: float, g_val: float) -> None:
        b_curr = energy_bucket(rem_energy)
        lst = visited_states.setdefault(node_id, [])
        lst.append((b_curr, g_val))

    while open_heap:
        _, g_curr, _, curr_node, curr_energy, path, events, travel_t, charge_t, consumed = heapq.heappop(open_heap)

        if is_dominated(curr_node, curr_energy, g_curr):
            continue
        record_visited(curr_node, curr_energy, g_curr)
        expanded_nodes += 1

        if curr_node == goal:
            elapsed_ms = (time.perf_counter() - start_perf) * 1000.0
            return RouteResult(
                algorithm="astar_energy",
                scenario_name=vehicle.scenario_name,
                found=True,
                is_energy_feasible=True,
                path=path,
                total_time=round(g_curr, 2),
                travel_time=round(travel_t, 2),
                charging_time=round(charge_t, 2),
                energy_consumed=round(consumed, 2),
                remaining_energy=round(curr_energy, 2),
                charging_events=events,
                expanded_nodes=expanded_nodes,
                runtime_ms=round(elapsed_ms, 3),
                failure_reason=None,
            )

        # Thử các phương án sạc tại nút hiện tại (nếu là trạm sạc)
        charge_targets = _build_charge_targets(gmap, curr_node, curr_energy, vehicle.max_energy)

        for target_energy in charge_targets:
            added_energy = max(0.0, target_energy - curr_energy)
            node_obj = gmap.nodes[curr_node]
            rate = node_obj.charge_rate_per_min if node_obj.charge_rate_per_min > 0 else vehicle.default_charge_rate_per_min
            extra_charge_time = (added_energy / rate) if added_energy > 1e-9 else 0.0

            new_events = list(events)
            if added_energy > 1e-9:
                new_events.append(
                    ChargingEvent(
                        node_id=curr_node,
                        energy_before=round(curr_energy, 2),
                        energy_after=round(target_energy, 2),
                        charge_time=round(extra_charge_time, 2),
                    )
                )

            for edge in gmap.get_neighbors(curr_node):
                if target_energy + 1e-9 < edge.energy_cost:
                    continue  # Không đủ năng lượng để đi qua cạnh này

                next_energy = max(0.0, target_energy - edge.energy_cost)
                new_travel_t = travel_t + edge.travel_time
                new_charge_t = charge_t + extra_charge_time
                new_g = new_travel_t + new_charge_t

                if is_dominated(edge.v, next_energy, new_g):
                    continue

                seq += 1
                f_score = new_g + h_func(edge.v)
                heapq.heappush(
                    open_heap,
                    (
                        f_score,
                        new_g,
                        seq,
                        edge.v,
                        next_energy,
                        path + [edge.v],
                        new_events,
                        new_travel_t,
                        new_charge_t,
                        consumed + edge.energy_cost,
                    ),
                )

    elapsed_ms = (time.perf_counter() - start_perf) * 1000.0
    return RouteResult(
        algorithm="astar_energy",
        scenario_name=vehicle.scenario_name,
        found=False,
        is_energy_feasible=False,
        expanded_nodes=expanded_nodes,
        runtime_ms=round(elapsed_ms, 3),
        failure_reason="Không tìm thấy lộ trình khả thi thỏa mãn giới hạn năng lượng và trạm sạc.",
    )