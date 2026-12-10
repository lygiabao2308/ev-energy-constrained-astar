from __future__ import annotations

from src.astar_energy import run_astar_energy
from src.map_generator import Edge, GeneratedMap, Node
from src.models import VehicleSpec


def _build_charging_map() -> GeneratedMap:
    # Đường 0 -> 1 (nhanh: 4 phút, tốn 25 pin), sau đó 1 -> 2 (tốn 25 pin).
    # Nếu pin ban đầu chỉ có 30, xe cần sạc tại trạm 1 để đi tiếp tới 2.
    nodes = {
        0: Node(node_id=0, x=0.0, y=0.0, is_charging_station=False),
        1: Node(node_id=1, x=10.0, y=0.0, is_charging_station=True, charge_rate_per_min=10.0),
        2: Node(node_id=2, x=20.0, y=0.0, is_charging_station=False),
    }
    adjacency = {
        0: [Edge(u=0, v=1, distance=10.0, travel_time=4.0, energy_cost=25.0)],
        1: [Edge(u=1, v=2, distance=10.0, travel_time=5.0, energy_cost=25.0)],
        2: [],
    }
    return GeneratedMap(
        mssv="TEST002",
        seed=456,
        start_node=0,
        goal_node=2,
        nodes=nodes,
        adjacency=adjacency,
        charging_station_ids=[1],
    )


def test_astar_energy_charges_at_station_to_reach_goal() -> None:
    gmap = _build_charging_map()
    veh = VehicleSpec(scenario_name="need_charge", max_energy=60.0, initial_energy=30.0)
    res = run_astar_energy(gmap, veh, speed_units_per_min=2.5)

    assert res.found is True
    assert res.is_energy_feasible is True
    assert res.path == [0, 1, 2]
    assert len(res.charging_events) >= 1
    assert res.charging_time > 0.0
    assert res.total_time >= 9.0


def test_astar_energy_returns_not_found_when_impossible() -> None:
    gmap = _build_charging_map()
    # Cạnh đầu tiên tốn 25 pin, nếu pin tối đa và ban đầu chỉ có 10 thì không thể rời nút 0
    veh = VehicleSpec(scenario_name="impossible", max_energy=10.0, initial_energy=10.0)
    res = run_astar_energy(gmap, veh, speed_units_per_min=2.5)

    assert res.found is False
    assert res.is_energy_feasible is False