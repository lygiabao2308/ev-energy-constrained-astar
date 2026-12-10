from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class VehicleSpec:
    """Thông số giới hạn năng lượng của xe điện trong một kịch bản."""

    scenario_name: str
    max_energy: float
    initial_energy: float
    default_charge_rate_per_min: float = 2.5

    def __post_init__(self) -> None:
        if self.max_energy <= 0:
            raise ValueError("max_energy phải > 0.")
        if not (0.0 <= self.initial_energy <= self.max_energy):
            raise ValueError("initial_energy phải nằm trong khoảng [0, max_energy].")
        if self.default_charge_rate_per_min <= 0:
            raise ValueError("default_charge_rate_per_min phải > 0.")


@dataclass
class ChargingEvent:
    """Ghi nhận một lần sạc pin tại trạm."""

    node_id: int
    energy_before: float
    energy_after: float
    charge_time: float


@dataclass
class RouteResult:
    """Kết quả trả về của thuật toán tìm lộ trình."""

    algorithm: str
    scenario_name: str
    found: bool
    is_energy_feasible: bool
    path: List[int] = field(default_factory=list)
    total_time: float = 0.0
    travel_time: float = 0.0
    charging_time: float = 0.0
    energy_consumed: float = 0.0
    remaining_energy: float = 0.0
    charging_events: List[ChargingEvent] = field(default_factory=list)
    expanded_nodes: int = 0
    runtime_ms: float = 0.0
    failure_reason: Optional[str] = None