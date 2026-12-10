from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Tuple

from src.astar_energy import run_astar_energy
from src.astar_standard import run_astar_standard
from src.map_generator import GeneratedMap, MapGenerator
from src.models import RouteResult, VehicleSpec


def load_scenario_config(config_path: str | Path, scenario_name: Optional[str] = None) -> Tuple[GeneratedMap, VehicleSpec, float]:
    data = json.loads(Path(config_path).read_text(encoding="utf-8"))
    gen = MapGenerator.from_config(config_path)
    gmap = gen.generate()

    limits = data.get("energy_limits", [])
    if not limits:
        raise ValueError("config/experiments.json cần có ít nhất 1 phần tử trong 'energy_limits'.")

    chosen = None
    if scenario_name:
        for item in limits:
            if item.get("name") == scenario_name:
                chosen = item
                break
        if chosen is None:
            available = [x.get("name") for x in limits]
            raise ValueError(f"Không tìm thấy kịch bản '{scenario_name}'. Các kịch bản hiện có: {available}")
    else:
        chosen = limits[0]

    default_rate = data.get("map_spec", {}).get("default_charge_rate_per_min", 2.5)
    speed = data.get("map_spec", {}).get("speed_units_per_min", 4.0)

    vehicle = VehicleSpec(
        scenario_name=chosen["name"],
        max_energy=float(chosen["max_energy"]),
        initial_energy=float(chosen["initial_energy"]),
        default_charge_rate_per_min=float(default_rate),
    )
    return gmap, vehicle, float(speed)


def run_single_scenario(
    config_path: str | Path = "config/experiments.json",
    scenario_name: Optional[str] = None,
) -> Dict[str, RouteResult]:
    gmap, vehicle, speed = load_scenario_config(config_path, scenario_name)
    res_std = run_astar_standard(gmap, vehicle, speed_units_per_min=speed)
    res_eng = run_astar_energy(gmap, vehicle, speed_units_per_min=speed)
    return {"standard": res_std, "energy": res_eng}


def _print_result(res: RouteResult) -> None:
    print(f"  [{res.algorithm}] found={res.found} | feasible={res.is_energy_feasible}")
    print(f"    Path          : {res.path}")
    print(f"    Total time    : {res.total_time:.2f} (travel={res.travel_time:.2f}, charge={res.charging_time:.2f})")
    print(f"    Energy        : consumed={res.energy_consumed:.2f}, remaining={res.remaining_energy:.2f}, charges={len(res.charging_events)}")
    print(f"    Expanded nodes: {res.expanded_nodes} | runtime={res.runtime_ms:.3f} ms")
    if res.failure_reason:
        print(f"    Note/Reason   : {res.failure_reason}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy mô phỏng 1 kịch bản lộ trình xe điện.")
    parser.add_argument("--config", default="config/experiments.json", help="Đường dẫn file cấu hình JSON")
    parser.add_argument("--scenario", default=None, help="Tên kịch bản (vd: low_energy, medium_energy, high_energy)")
    args = parser.parse_args()

    gmap, vehicle, _ = load_scenario_config(args.config, args.scenario)
    results = run_single_scenario(args.config, args.scenario)

    print(f"=== KỊCH BẢN: {vehicle.scenario_name} | MSSV: {gmap.mssv} (Seed: {gmap.seed}) ===")
    print(f"Start={gmap.start_node} -> Goal={gmap.goal_node} | Stations={gmap.charging_station_ids}")
    print(f"Pin ban đầu={vehicle.initial_energy} / Tối đa={vehicle.max_energy}")
    print("--- A* thông thường ---")
    _print_result(results["standard"])
    print("--- A* mở rộng (có ràng buộc năng lượng) ---")
    _print_result(results["energy"])


if __name__ == "__main__":
    main()