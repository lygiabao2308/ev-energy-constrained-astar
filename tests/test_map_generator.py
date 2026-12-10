from __future__ import annotations

from src.map_generator import MapGenerator, mssv_to_seed


def test_mssv_seed_reproducibility() -> None:
    assert mssv_to_seed("2451000001") == mssv_to_seed("2451000001")
    assert mssv_to_seed("2451000001") != mssv_to_seed("2451000002")


def test_generated_map_consistency_and_stations() -> None:
    gen1 = MapGenerator(mssv="2451000001", num_nodes=25, num_charging_stations=5)
    gen2 = MapGenerator(mssv="2451000001", num_nodes=25, num_charging_stations=5)

    m1 = gen1.generate()
    m2 = gen2.generate()

    assert m1.seed == m2.seed
    assert m1.charging_station_ids == m2.charging_station_ids
    assert len(m1.nodes) == 25
    assert len(m1.charging_station_ids) == 5
    assert m1.start_node in m1.nodes
    assert m1.goal_node in m1.nodes
    assert m1.start_node != m1.goal_node