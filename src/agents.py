"""Agent classes for the crowd-shipping ABM.

Pure-Python dataclasses with mesa-compatible attribute shape. Phase B will
port to mesa.Agent subclasses for native agent registry + batch_run support.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


@dataclass
class Passenger:
    id: int
    origin_lat: float
    origin_lon: float
    dest_lat: float
    dest_lon: float
    willingness_threshold_km: float
    reward_min: float
    trust_score: float
    carrying_parcel_id: Optional[int] = None

    def decide_accept(self, parcel: "Parcel") -> tuple[bool, str]:
        if self.carrying_parcel_id is not None:
            return False, "already_carrying"

        direct = haversine_km(
            self.origin_lat, self.origin_lon, self.dest_lat, self.dest_lon
        )
        via = (
            haversine_km(self.origin_lat, self.origin_lon, parcel.origin_lat, parcel.origin_lon)
            + haversine_km(parcel.origin_lat, parcel.origin_lon, parcel.dest_lat, parcel.dest_lon)
            + haversine_km(parcel.dest_lat, parcel.dest_lon, self.dest_lat, self.dest_lon)
        )
        detour_km = via - direct

        if detour_km > self.willingness_threshold_km:
            return False, "detour_exceeded"
        if parcel.reward < self.reward_min:
            return False, "reward_below_threshold"
        if self.trust_score < 0.3:
            return False, "trust_below_floor"
        return True, "accept"


@dataclass
class Parcel:
    id: int
    origin_lat: float
    origin_lon: float
    dest_lat: float
    dest_lon: float
    reward: float
    urgency: str
    assigned_to: Optional[int] = None
    delivered: bool = False
    age_steps: int = 0
