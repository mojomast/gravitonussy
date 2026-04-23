"""Pydantic data models for Graviton."""
from typing import Dict, List, Optional, Set
from pydantic import BaseModel


class RepoConfig(BaseModel):
    modules: int = 50
    dark_matter: int = 12
    seed: Optional[int] = None


class RepoMeta(BaseModel):
    id: str
    modules: List[str]
    dark_matter: List[str]
    graph: Dict[str, List[str]]
    seed: int
    visible_mass: Dict[str, int]
    files: Dict[str, str]
    tests: Dict[str, str]
    docs: Dict[str, str]
    detections: Set[str] = set()
    extractions: List[dict] = []


class SpawnResponse(BaseModel):
    id: str
    modules: int
    dark_matter: int
    seed: int
    total_visible_mass: int


class LensingResult(BaseModel):
    module: str
    kappa: float
    shear: float
    verdict: str


class RotationResult(BaseModel):
    module: str
    radius: int
    velocity: int
    keplerian: float
    anomaly: bool


class CMBPeak(BaseModel):
    ell: int
    power: float
    sigma: float
    module: str


class WeakLensingResult(BaseModel):
    grid: List[List[float]]
    max_kappa: float
    max_location: tuple


class BAOResult(BaseModel):
    xi: List[float]
    measured_peak: float
    expected_peak: float
    deviation_sigma: float


class EventHorizonResult(BaseModel):
    module: str
    schwarzschild_radius: float
    safe: bool
    external_refs: int
    exports: int


class ExcavateRequest(BaseModel):
    target: str
    mode: str


class ExcavateResult(BaseModel):
    target: str
    mode: str
    schwarzschild_radius: float
    test_failures: int
    preserved_mass: int
    total_mass: int
    score: int


class VerdictResult(BaseModel):
    true_positives: int
    false_positives: int
    false_negatives: int
    precision: float
    recall: float
    f1: float
    extraction_safety: float
    grade: str
