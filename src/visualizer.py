from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import matplotlib.pyplot as plt

from src.astar_energy import run_astar_energy
from src.astar_standard import run_astar_standard
from src.map_generator import GeneratedMap, MapGenerator
from src.models import RouteResult, VehicleSpec


def plot_route_map(
    gmap: GeneratedMap,
    res_std: RouteResult,
    res_eng: RouteResult,
    output_path: str | Path,
) -> None:
    fig, ax = plt.subplots(figsize=(9, 7))

    # Vẽ tất cả các cạnh nền
    drawn_edges = set()
    for u, edges in gmap.adjacency.items():
        for e in edges:
            pair = (min(u, e.v), max(u, e.v))
            if pair in drawn_edges:
                continue
            drawn_edges.add(pair)
            n1, n2 = gmap.nodes[u], gmap.nodes[e.v]
            ax.plot([n1.x, n2.x], [n1.y, n2.y], color="#CBD5E1", linewidth=1.0, zorder=1)

    # Vẽ lộ trình A* thường
    if res_std.path:
        sx = [gmap.nodes[i].x for i in res_std.path]
        sy = [gmap.nodes[i].y for i in res_std.path]
        style = "--" if not res_std.is_energy_feasible else "-."
        ax.plot(sx, sy, linestyle=style, color="#EF4444", linewidth=2.0, label="A* thường", zorder=2)

    # Vẽ lộ trình A* năng lượng
    if res_eng.path:
        ex = [gmap.nodes[i].x for i in res_eng.path]
        ey = [gmap.nodes[i].y for i in res_eng.path]
        ax.plot(ex, ey, linestyle="-", color="#2563EB", linewidth=2.5, label="A* mở rộng (năng lượng)", zorder=3)

    # Vẽ các nút thông thường & trạm sạc
    normal_ids = [
        nid for nid in gmap.nodes
        if nid not in gmap.charging_station_ids and nid not in (gmap.start_node, gmap.goal_node)
    ]
    ax.scatter(
        [gmap.nodes[i].x for i in normal_ids],
        [gmap.nodes[i].y for i in normal_ids],
        color="#64748B",
        s=45,
        label="Nút giao thông",
        zorder=4,
    )

    if gmap.charging_station_ids:
        ax.scatter(
            [gmap.nodes[i].x for i in gmap.charging_station_ids],
            [gmap.nodes[i].y for i in gmap.charging_station_ids],
            color="#10B981",
            marker="^",
            s=110,
            label="Trạm sạc",
            zorder=5,
        )

    s_node = gmap.nodes[gmap.start_node]
    g_node = gmap.nodes[gmap.goal_node]
    ax.scatter([s_node.x], [s_node.y], color="#F59E0B", marker="s", s=130, label=f"Start ({gmap.start_node})", zorder=6)
    ax.scatter([g_node.x], [g_node.y], color="#7C3AED", marker="*", s=180, label=f"Goal ({gmap.goal_node})", zorder=6)

    for nid, n in gmap.nodes.items():
        ax.annotate(str(nid), (n.x, n.y), textcoords="offset points", xytext=(4, 4), fontsize=8)

    ax.set_title(f"Lộ trình EV - MSSV {gmap.mssv} | Kịch bản: {res_eng.scenario_name}")
    ax.set_xlabel("Tọa độ X")
    ax.set_ylabel("Tọa độ Y")
    ax.legend(loc="best", fontsize=8)
    ax.grid(True, linestyle=":", alpha=0.5)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def plot_benchmark_bars(rows: List[Dict[str, Any]], output_dir: str | Path = "outputs/charts") -> None:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    scenarios = []
    for r in rows:
        if r["scenario"] not in scenarios:
            scenarios.append(r["scenario"])

    std_times = [next(r["total_time"] for r in rows if r["scenario"] == s and r["algorithm"] == "astar_standard") for s in scenarios]
    eng_times = [next(r["total_time"] for r in rows if r["scenario"] == s and r["algorithm"] == "astar_energy") for s in scenarios]

    std_exp = [next(r["expanded_nodes"] for r in rows if r["scenario"] == s and r["algorithm"] == "astar_standard") for s in scenarios]
    eng_exp = [next(r["expanded_nodes"] for r in rows if r["scenario"] == s and r["algorithm"] == "astar_energy") for s in scenarios]

    x = range(len(scenarios))
    w = 0.36

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar([i - w / 2 for i in x], std_times, width=w, label="A* thông thường", color="#F87171")
    ax.bar([i + w / 2 for i in x], eng_times, width=w, label="A* mở rộng (năng lượng)", color="#3B82F6")
    ax.set_xticks(list(x))
    ax.set_xticklabels(scenarios)
    ax.set_ylabel("Tổng thời gian (phút)")
    ax.set_title("So sánh tổng thời gian theo mức giới hạn năng lượng")
    ax.legend()
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    fig.tight_layout()
    fig.savefig(out_dir / "compare_total_time.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar([i - w / 2 for i in x], std_exp, width=w, label="A* thông thường", color="#FBBF24")
    ax.bar([i + w / 2 for i in x], eng_exp, width=w, label="A* mở rộng (năng lượng)", color="#10B981")
    ax.set_xticks(list(x))
    ax.set_xticklabels(scenarios)
    ax.set_ylabel("Số nút / trạng thái mở rộng")
    ax.set_title("So sánh số nút mở rộng theo mức giới hạn năng lượng")
    ax.legend()
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    fig.tight_layout()
    fig.savefig(out_dir / "compare_expanded_nodes.png", dpi=150)
    plt.close(fig)


def generate_all_charts(config_path: str | Path = "config/experiments.json") -> None:
    data = json.loads(Path(config_path).read_text(encoding="utf-8"))
    gmap = MapGenerator.from_config(config_path).generate()
    default_rate = float(data.get("map_spec", {}).get("default_charge_rate_per_min", 2.5))
    speed = float(data.get("map_spec", {}).get("speed_units_per_min", 4.0))

    summary_path = Path("outputs/reports/summary_results.json")
    if summary_path.exists():
        rows = json.loads(summary_path.read_text(encoding="utf-8"))
        plot_benchmark_bars(rows, output_dir="outputs/charts")

    for item in data.get("energy_limits", []):
        veh = VehicleSpec(
            scenario_name=item["name"],
            max_energy=float(item["max_energy"]),
            initial_energy=float(item["initial_energy"]),
            default_charge_rate_per_min=default_rate,
        )
        res_std = run_astar_standard(gmap, veh, speed_units_per_min=speed)
        res_eng = run_astar_energy(gmap, veh, speed_units_per_min=speed)
        plot_route_map(gmap, res_std, res_eng, Path("outputs/charts") / f"route_{veh.scenario_name}.png")


if __name__ == "__main__":
    generate_all_charts()
    print("Đã xuất biểu đồ vào outputs/charts/")