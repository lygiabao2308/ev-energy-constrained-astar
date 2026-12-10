from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class Node:
    node_id: int
    x: float
    y: float
    is_charging_station: bool = False
    charge_rate_per_min: float = 0.0


@dataclass(frozen=True)
class Edge:
    u: int
    v: int
    distance: float
    travel_time: float
    energy_cost: float


@dataclass
class GeneratedMap:
    mssv: str
    seed: int
    start_node: int
    goal_node: int
    nodes: Dict[int, Node] = field(default_factory=dict)
    adjacency: Dict[int, List[Edge]] = field(default_factory=dict)
    charging_station_ids: List[int] = field(default_factory=list)

    def get_neighbors(self, node_id: int) -> List[Edge]:
        return self.adjacency.get(node_id, [])


def mssv_to_seed(mssv: str) -> int:
    """Chuyển chuỗi MSSV thành số nguyên seed cố định trên mọi máy và mọi phiên chạy."""
    cleaned = mssv.strip()
    if not cleaned:
        raise ValueError("MSSV không được để trống.")
    digest = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
    return int(digest[:16], 16)


class MapGenerator:
    """Tự sinh bản đồ nút giao thông, cung đường và trạm sạc theo MSSV."""

    def __init__(
        self,
        mssv: str,
        num_nodes: int = 25,
        grid_size: float = 100.0,
        extra_edges: int = 18,
        num_charging_stations: int = 5,
        speed_units_per_min: float = 4.0,
        energy_per_unit_dist: float = 1.2,
        default_charge_rate_per_min: float = 2.5,
        start_node: int = 0,
        goal_node: Optional[int] = None,
    ) -> None:
        if num_nodes < 4:
            raise ValueError("num_nodes phải >= 4.")
        if goal_node is None:
            goal_node = num_nodes - 1
        if not (0 <= start_node < num_nodes) or not (0 <= goal_node < num_nodes):
            raise ValueError("start_node và goal_node phải nằm trong [0, num_nodes - 1].")
        if start_node == goal_node:
            raise ValueError("start_node và goal_node không được trùng nhau.")

        self.mssv = mssv.strip()
        self.seed = mssv_to_seed(self.mssv)
        self.num_nodes = num_nodes
        self.grid_size = grid_size
        self.extra_edges = extra_edges
        self.num_charging_stations = min(num_charging_stations, max(1, num_nodes - 2))
        self.speed_units_per_min = speed_units_per_min
        self.energy_per_unit_dist = energy_per_unit_dist
        self.default_charge_rate_per_min = default_charge_rate_per_min
        self.start_node = start_node
        self.goal_node = goal_node

    @classmethod
    def from_config(cls, config_path: str | Path) -> "MapGenerator":
        data = json.loads(Path(config_path).read_text(encoding="utf-8"))
        spec = data.get("map_spec", {})
        return cls(
            mssv=data["mssv"],
            num_nodes=spec.get("num_nodes", 25),
            grid_size=spec.get("grid_size", 100.0),
            extra_edges=spec.get("extra_edges", 18),
            num_charging_stations=spec.get("num_charging_stations", 5),
            speed_units_per_min=spec.get("speed_units_per_min", 4.0),
            energy_per_unit_dist=spec.get("energy_per_unit_dist", 1.2),
            default_charge_rate_per_min=spec.get("default_charge_rate_per_min", 2.5),
            start_node=data.get("start_node", 0),
            goal_node=data.get("goal_node", spec.get("num_nodes", 25) - 1),
        )

    def _euclidean(self, a: Tuple[float, float], b: Tuple[float, float]) -> float:
        return math.hypot(a[0] - b[0], a[1] - b[1])

    def _make_edge(self, u: int, v: int, coords: Dict[int, Tuple[float, float]], rng: random.Random) -> Edge:
        dist = round(self._euclidean(coords[u], coords[v]), 2)
        # Thêm biến thiên nhỏ theo MSSV để mô phỏng mật độ giao thông/độ dốc khác nhau
        time_factor = rng.uniform(0.85, 1.35)
        energy_factor = rng.uniform(0.85, 1.35)
        travel_time = round((dist / self.speed_units_per_min) * time_factor, 2)
        energy_cost = round(dist * self.energy_per_unit_dist * energy_factor, 2)
        return Edge(u=u, v=v, distance=dist, travel_time=travel_time, energy_cost=energy_cost)

    def generate(self) -> GeneratedMap:
        rng = random.Random(self.seed)

        # 1. Sinh tọa độ 2D cho các nút (đặt start ở góc trái dưới, goal ở góc phải trên để trực quan)
        coords: Dict[int, Tuple[float, float]] = {}
        for i in range(self.num_nodes):
            if i == self.start_node:
                x = round(rng.uniform(5.0, self.grid_size * 0.2), 2)
                y = round(rng.uniform(5.0, self.grid_size * 0.25), 2)
            elif i == self.goal_node:
                x = round(rng.uniform(self.grid_size * 0.8, self.grid_size - 5.0), 2)
                y = round(rng.uniform(self.grid_size * 0.75, self.grid_size - 5.0), 2)
            else:
                x = round(rng.uniform(5.0, self.grid_size - 5.0), 2)
                y = round(rng.uniform(5.0, self.grid_size - 5.0), 2)
            coords[i] = (x, y)

        # 2. Chọn các nút làm trạm sạc (tránh nút start/goal nếu đủ nút)
        candidates = [i for i in range(self.num_nodes) if i not in (self.start_node, self.goal_node)]
        station_ids = sorted(rng.sample(candidates, k=min(self.num_charging_stations, len(candidates))))
        station_set = set(station_ids)

        nodes: Dict[int, Node] = {}
        adjacency: Dict[int, List[Edge]] = {i: [] for i in range(self.num_nodes)}
        for i in range(self.num_nodes):
            is_station = i in station_set
            rate = round(self.default_charge_rate_per_min * rng.uniform(0.8, 1.3), 2) if is_station else 0.0
            nodes[i] = Node(
                node_id=i,
                x=coords[i][0],
                y=coords[i][1],
                is_charging_station=is_station,
                charge_rate_per_min=rate,
            )

        # 3. Tạo đường nối liên thông cơ bản để luôn tồn tại đường đi từ start đến goal
        existing_pairs = set()

        def add_undirected_edge(a: int, b: int) -> None:
            if a == b:
                return
            pair = (min(a, b), max(a, b))
            if pair in existing_pairs:
                return
            existing_pairs.add(pair)
            adjacency[a].append(self._make_edge(a, b, coords, rng))
            adjacency[b].append(self._make_edge(b, a, coords, rng))

        order = list(range(self.num_nodes))
        rng.shuffle(order)
        # Đảm bảo start_node đứng đầu và goal_node đứng cuối trong chuỗi xương sống
        order.remove(self.start_node)
        order.remove(self.goal_node)
        backbone = [self.start_node] + order + [self.goal_node]

        for idx in range(len(backbone) - 1):
            add_undirected_edge(backbone[idx], backbone[idx + 1])

        # 4. Thêm các cạnh phụ ưu tiên các nút gần nhau để đồ thị giống mạng lưới giao thông
        all_pairs = [
            (i, j, self._euclidean(coords[i], coords[j]))
            for i in range(self.num_nodes)
            for j in range(i + 1, self.num_nodes)
        ]
        all_pairs.sort(key=lambda item: item[2])
        nearby_pool = all_pairs[: max(self.extra_edges * 2, len(all_pairs) // 2)]
        rng.shuffle(nearby_pool)

        added = 0
        for u, v, _ in nearby_pool:
            if added >= self.extra_edges:
                break
            pair = (u, v)
            if pair not in existing_pairs:
                add_undirected_edge(u, v)
                added += 1

        return GeneratedMap(
            mssv=self.mssv,
            seed=self.seed,
            start_node=self.start_node,
            goal_node=self.goal_node,
            nodes=nodes,
            adjacency=adjacency,
            charging_station_ids=station_ids,
        )


if __name__ == "__main__":
    cfg_path = Path("config/experiments.json")
    gen = MapGenerator.from_config(cfg_path) if cfg_path.exists() else MapGenerator(mssv="2451000001")
    gmap = gen.generate()
    print(f"MSSV: {gmap.mssv} | Seed: {gmap.seed}")
    print(f"Start: {gmap.start_node} -> Goal: {gmap.goal_node}")
    print(f"Số nút: {len(gmap.nodes)} | Trạm sạc tại các nút: {gmap.charging_station_ids}")
    print(f"Số cạnh từ nút {gmap.start_node}: {len(gmap.get_neighbors(gmap.start_node))}")