from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, List

from src.astar_energy import run_astar_energy
from src.astar_standard import run_astar_standard
from src.map_generator import MapGenerator
from src.models import RouteResult, VehicleSpec


def _result_to_row(mssv: str, seed: int, vehicle: VehicleSpec, res: RouteResult) -> Dict[str, Any]:
    return {
        "mssv": mssv,
        "seed": seed,
        "scenario": vehicle.scenario_name,
        "max_energy": vehicle.max_energy,
        "initial_energy": vehicle.initial_energy,
        "algorithm": res.algorithm,
        "found": res.found,
        "is_energy_feasible": res.is_energy_feasible,
        "total_time": res.total_time,
        "travel_time": res.travel_time,
        "charging_time": res.charging_time,
        "energy_consumed": res.energy_consumed,
        "remaining_energy": res.remaining_energy,
        "num_charges": len(res.charging_events),
        "expanded_nodes": res.expanded_nodes,
        "runtime_ms": res.runtime_ms,
        "path": " -> ".join(str(x) for x in res.path),
        "failure_reason": res.failure_reason or "",
    }


def run_benchmark(config_path: str | Path = "config/experiments.json") -> List[Dict[str, Any]]:
    cfg_file = Path(config_path)
    data = json.loads(cfg_file.read_text(encoding="utf-8"))
    gen = MapGenerator.from_config(cfg_file)
    gmap = gen.generate()

    limits = data.get("energy_limits", [])
    if len(limits) < 3:
        raise ValueError("Đề yêu cầu thử nghiệm với tối thiểu 3 mức giới hạn năng lượng khác nhau.")

    default_rate = float(data.get("map_spec", {}).get("default_charge_rate_per_min", 2.5))
    speed = float(data.get("map_spec", {}).get("speed_units_per_min", 4.0))

    rows: List[Dict[str, Any]] = []
    for item in limits:
        vehicle = VehicleSpec(
            scenario_name=item["name"],
            max_energy=float(item["max_energy"]),
            initial_energy=float(item["initial_energy"]),
            default_charge_rate_per_min=default_rate,
        )
        res_std = run_astar_standard(gmap, vehicle, speed_units_per_min=speed)
        res_eng = run_astar_energy(gmap, vehicle, speed_units_per_min=speed)

        rows.append(_result_to_row(gmap.mssv, gmap.seed, vehicle, res_std))
        rows.append(_result_to_row(gmap.mssv, gmap.seed, vehicle, res_eng))

    out_dir = Path("outputs/reports")
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "summary_results.json"
    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    csv_path = out_dir / "summary_results.csv"
    fieldnames = list(rows[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy benchmark so sánh A* thường và A* năng lượng.")
    parser.add_argument("--config", default="config/experiments.json", help="Đường dẫn file cấu hình JSON")
    args = parser.parse_args()

    rows = run_benchmark(args.config)
    print(f"Đã hoàn tất benchmark {len(rows) // 2} kịch bản. Kết quả lưu tại outputs/reports/")
    for r in rows:
        print(
            f"- [{r['scenario']}] {r['algorithm']}: feasible={r['is_energy_feasible']} | "
            f"time={r['total_time']} | charges={r['num_charges']} | expanded={r['expanded_nodes']}"
        )


if __name__ == "__main__":
    main()from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any, Dict, List

from src.astar_energy import run_astar_energy
from src.astar_standard import run_astar_standard
from src.map_generator import MapGenerator
from src.models import RouteResult, VehicleSpec


def _result_to_row(mssv: str, seed: int, vehicle: VehicleSpec, res: RouteResult) -> Dict[str, Any]:
    return {
        "mssv": mssv,
        "seed": seed,
        "scenario": vehicle.scenario_name,
        "max_energy": vehicle.max_energy,
        "initial_energy": vehicle.initial_energy,
        "algorithm": res.algorithm,
        "found": res.found,
        "is_energy_feasible": res.is_energy_feasible,
        "total_time": res.total_time,
        "travel_time": res.travel_time,
        "charging_time": res.charging_time,
        "energy_consumed": res.energy_consumed,
        "remaining_energy": res.remaining_energy,
        "num_charges": len(res.charging_events),
        "expanded_nodes": res.expanded_nodes,
        "runtime_ms": res.runtime_ms,
        "path": " -> ".join(str(x) for x in res.path),
        "failure_reason": res.failure_reason or "",
    }


def run_benchmark(config_path: str | Path = "config/experiments.json") -> List[Dict[str, Any]]:
    cfg_file = Path(config_path)
    data = json.loads(cfg_file.read_text(encoding="utf-8"))
    gen = MapGenerator.from_config(cfg_file)
    gmap = gen.generate()

    limits = data.get("energy_limits", [])
    if len(limits) < 3:
        raise ValueError("Đề yêu cầu thử nghiệm với tối thiểu 3 mức giới hạn năng lượng khác nhau.")

    default_rate = float(data.get("map_spec", {}).get("default_charge_rate_per_min", 2.5))
    speed = float(data.get("map_spec", {}).get("speed_units_per_min", 4.0))

    rows: List[Dict[str, Any]] = []
    for item in limits:
        vehicle = VehicleSpec(
            scenario_name=item["name"],
            max_energy=float(item["max_energy"]),
            initial_energy=float(item["initial_energy"]),
            default_charge_rate_per_min=default_rate,
        )
        res_std = run_astar_standard(gmap, vehicle, speed_units_per_min=speed)
        res_eng = run_astar_energy(gmap, vehicle, speed_units_per_min=speed)

        rows.append(_result_to_row(gmap.mssv, gmap.seed, vehicle, res_std))
        rows.append(_result_to_row(gmap.mssv, gmap.seed, vehicle, res_eng))

    out_dir = Path("outputs/reports")
    out_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / "summary_results.json"
    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    csv_path = out_dir / "summary_results.csv"
    fieldnames = list(rows[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy benchmark so sánh A* thường và A* năng lượng.")
    parser.add_argument("--config", default="config/experiments.json", help="Đường dẫn file cấu hình JSON")
    args = parser.parse_args()

    rows = run_benchmark(args.config)
    print(f"Đã hoàn tất benchmark {len(rows) // 2} kịch bản. Kết quả lưu tại outputs/reports/")
    for r in rows:
        print(
            f"- [{r['scenario']}] {r['algorithm']}: feasible={r['is_energy_feasible']} | "
            f"time={r['total_time']} | charges={r['num_charges']} | expanded={r['expanded_nodes']}"
        )


if __name__ == "__main__":
    main()