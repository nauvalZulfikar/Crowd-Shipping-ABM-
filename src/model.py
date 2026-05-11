"""CrowdShippingModel orchestrator — spawn parcels, match, deliver, log."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from src.agents import Parcel, Passenger


@dataclass
class CrowdShippingModel:
    n_passengers: int = 50
    reward_mean_target: float = 25.0
    threshold_mean_target: float = 2.0
    parcel_arrival_lambda: float = 2.0
    seed: int = 42

    bbox_lat: tuple[float, float] = (52.45, 52.52)
    bbox_lon: tuple[float, float] = (-1.95, -1.85)

    passengers: list[Passenger] = field(default_factory=list)
    parcels: list[Parcel] = field(default_factory=list)
    step_count: int = 0
    _next_parcel_id: int = 0
    _rng: random.Random = field(default=None)  # type: ignore

    def __post_init__(self):
        self._rng = random.Random(self.seed)
        self._spawn_passengers()

    def _rand_lat(self) -> float:
        return self._rng.uniform(*self.bbox_lat)

    def _rand_lon(self) -> float:
        return self._rng.uniform(*self.bbox_lon)

    def _spawn_passengers(self) -> None:
        self.passengers = []
        for i in range(self.n_passengers):
            self.passengers.append(
                Passenger(
                    id=i,
                    origin_lat=self._rand_lat(),
                    origin_lon=self._rand_lon(),
                    dest_lat=self._rand_lat(),
                    dest_lon=self._rand_lon(),
                    willingness_threshold_km=max(
                        0.5, self._rng.gauss(self.threshold_mean_target, 0.5)
                    ),
                    reward_min=max(
                        5.0, self._rng.gauss(self.reward_mean_target, 5.0)
                    ),
                    trust_score=self._rng.uniform(0.4, 0.95),
                )
            )

    def _spawn_parcels(self) -> None:
        n_new = min(5, max(0, int(self._rng.expovariate(1 / max(1e-6, self.parcel_arrival_lambda)))))
        for _ in range(n_new):
            self.parcels.append(
                Parcel(
                    id=self._next_parcel_id,
                    origin_lat=self._rand_lat(),
                    origin_lon=self._rand_lon(),
                    dest_lat=self._rand_lat(),
                    dest_lon=self._rand_lon(),
                    reward=max(5.0, self._rng.gauss(self.reward_mean_target + 10, 8)),
                    urgency=self._rng.choice(["low", "medium", "high"]),
                )
            )
            self._next_parcel_id += 1

    def _match(self) -> None:
        unassigned = [p for p in self.parcels if p.assigned_to is None and not p.delivered]
        free = [a for a in self.passengers if a.carrying_parcel_id is None]
        self._rng.shuffle(free)
        for parcel in unassigned:
            for pax in free:
                if pax.carrying_parcel_id is not None:
                    continue
                accept, _ = pax.decide_accept(parcel)
                if accept:
                    parcel.assigned_to = pax.id
                    pax.carrying_parcel_id = parcel.id
                    break

    def _deliver(self) -> None:
        for parcel in self.parcels:
            if parcel.assigned_to is not None and not parcel.delivered:
                if self._rng.random() < 0.3:
                    parcel.delivered = True
                    pax = next(a for a in self.passengers if a.id == parcel.assigned_to)
                    pax.carrying_parcel_id = None

    def step(self) -> None:
        self.step_count += 1
        self._spawn_parcels()
        self._match()
        self._deliver()

    def metrics(self) -> dict:
        total = len(self.parcels)
        assigned = sum(1 for p in self.parcels if p.assigned_to is not None)
        delivered = sum(1 for p in self.parcels if p.delivered)
        return {
            "step": self.step_count,
            "total_parcels": total,
            "assigned": assigned,
            "delivered": delivered,
            "acceptance_rate": assigned / total if total else 0.0,
            "delivery_rate": delivered / total if total else 0.0,
        }
