from __future__ import annotations

from src.astar_standard import run_astar_standard
from src.map_generator import Edge, GeneratedMap, Node
from src.models import VehicleSpec


def _build_small_map() -> GeneratedMap:
    nodes = {
        0: Node(node_id=0, x=0.0, y=0.0, is_charging_station=False),
        1: Node(node_id=1, x=10.0, y=0.0, is_charging_station=True, charge_rate_per_min=5.0),
        2: Node(node_id=2, x=20.0, y=0.0, is_charging_station=False),
    }
    adjacency = {
        0: [Edge(u=0, v=1, distance=10.0, travel_time=5.0, energy_cost=20.0)],
        1: [
            Edge(u=1, v=0, distance=10.0, travel_time=5.0, energy_cost=20.0),
            Edge(u=1, v=2, distance=10.0, travel_time=6.0, energy_cost=25.0),
        ],
        2: [Edge(u=2, v=1, distance=10.0, travel_time=6.0, energy_cost=25.0)],
    }
    return GeneratedMap(
        mssv="TEST001",
        seed=123,
        start_node=0,
        goal_node=2,
        nodes=nodes,
        adjacency=adjacency,
        charging_station_ids=[1],
    )


def test_astar_standard_finds_shortest_time_path() -> None:
    gmap = _build_small_map()
    veh = VehicleSpec(scenario_name="enough_energy", max_energy=100.0, initial_energy=100.0)
    res = run_astar_standard(gmap, veh, speed_units_per_min=2.0)

    assert res.found is True
    assert res.path == [0, 1, 2]
    assert res.total_time == 11.0
    assert res.is_energy_feasible is True


def test_astar_standard_flags_infeasible_when_out_of_energy() -> None:
    gmap = _build_small_map()
    # Chỉ có 30 năng lượng nhưng cung 0->1->2 tốn tổng 45 năng lượng
    veh = VehicleSpec(scenario_name="low_energy", max_energy=30.0, initial_energy=30.0)
    res = run_astar_standard(gmap, veh, speed_units_per_min=2.0)

    assert res.found is True
    assert res.path == [0, 1, 2]
    assert res.is_energy_feasible is False
    assert res.failure_reason is not None