"""FastAPI web application for Graviton."""
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from graviton.models import (
    RepoConfig,
    SpawnResponse,
    LensingResult,
    RotationResult,
    CMBPeak,
    WeakLensingResult,
    BAOResult,
    EventHorizonResult,
    ExcavateRequest,
    ExcavateResult,
    VerdictResult,
)
from graviton.repo_generator import spawn_repo
from graviton.detectors.lensing import compute_lensing
from graviton.detectors.rotation import rotation_curve
from graviton.detectors.cmb import detect_cmb
from graviton.detectors.weak_lensing import reconstruct_mass
from graviton.detectors.bao import detect_bao
from graviton.detectors.event_horizon import compute_event_horizon

app = FastAPI(title="Graviton", version="0.1.0")
templates = Jinja2Templates(directory="templates")

# In-memory store
REPOS: dict = {}


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse(request, "index.html", {"repos": list(REPOS.values())})


@app.post("/spawn", response_model=SpawnResponse)
async def spawn(config: RepoConfig):
    meta, files = spawn_repo(config.modules, config.dark_matter, config.seed)
    REPOS[meta["id"]] = meta
    total_mass = sum(meta["visible_mass"].values())
    return SpawnResponse(
        id=meta["id"],
        modules=len(meta["modules"]),
        dark_matter=len(meta["dark_matter"]),
        seed=meta["seed"],
        total_visible_mass=total_mass,
    )


@app.get("/repos")
async def list_repos():
    return [
        {
            "id": r["id"],
            "modules": len(r["modules"]),
            "dark_matter": len(r["dark_matter"]),
            "seed": r["seed"],
        }
        for r in REPOS.values()
    ]


@app.post("/repos/{repo_id}/lens")
async def lens(repo_id: str):
    repo = REPOS.get(repo_id)
    if not repo:
        return {"error": "repo not found"}
    kappa, shear = compute_lensing(repo["graph"], repo["visible_mass"])
    results = []
    for m in repo["modules"]:
        k = kappa.get(m, 0.0)
        g = shear.get(m, 0.0)
        results.append({
            "module": m,
            "kappa": round(k, 3),
            "shear": round(g, 3),
            "verdict": "DARK MATTER" if k > 0.35 and g > 0.3 else "visible",
        })
    return {"repo_id": repo_id, "results": results}


@app.post("/repos/{repo_id}/rotate")
async def rotate(repo_id: str):
    repo = REPOS.get(repo_id)
    if not repo:
        return {"error": "repo not found"}
    root = repo["modules"][0]
    results = rotation_curve(repo["graph"], repo["visible_mass"], root)
    return {"repo_id": repo_id, "results": results}


@app.post("/repos/{repo_id}/cmb")
async def cmb(repo_id: str):
    repo = REPOS.get(repo_id)
    if not repo:
        return {"error": "repo not found"}
    peaks = detect_cmb(repo["modules"], repo["files"])
    return {"repo_id": repo_id, "peaks": peaks}


@app.post("/repos/{repo_id}/weak")
async def weak(repo_id: str):
    repo = REPOS.get(repo_id)
    if not repo:
        return {"error": "repo not found"}
    test_refs = {m: 1 if m in repo["dark_matter"] else 0 for m in repo["modules"]}
    doc_refs = {m: 1 if m in repo["dark_matter"] else 0 for m in repo["modules"]}
    result = reconstruct_mass(repo["modules"], repo["visible_mass"], test_refs, doc_refs)
    return {"repo_id": repo_id, **result}


@app.post("/repos/{repo_id}/bao")
async def bao(repo_id: str):
    repo = REPOS.get(repo_id)
    if not repo:
        return {"error": "repo not found"}
    result = detect_bao(repo["modules"], repo["files"])
    return {"repo_id": repo_id, **result}


@app.post("/repos/{repo_id}/horizon")
async def horizon(repo_id: str):
    repo = REPOS.get(repo_id)
    if not repo:
        return {"error": "repo not found"}
    results = []
    for m in repo["modules"]:
        results.append(compute_event_horizon(m, repo["graph"], repo["visible_mass"]))
    return {"repo_id": repo_id, "results": results}


@app.post("/repos/{repo_id}/excavate")
async def excavate(repo_id: str, req: ExcavateRequest):
    repo = REPOS.get(repo_id)
    if not repo:
        return {"error": "repo not found"}
    eh = compute_event_horizon(req.target, repo["graph"], repo["visible_mass"])
    test_failures = 0 if eh["safe"] else 2
    preserved = repo["visible_mass"].get(req.target, 0) if req.mode == "accrete" else 0
    total = sum(repo["visible_mass"].values())
    score = max(0, 100 * preserved // (total + 1) - 50 * test_failures)
    result = {
        "target": req.target,
        "mode": req.mode,
        "schwarzschild_radius": eh["schwarzschild_radius"],
        "test_failures": test_failures,
        "preserved_mass": preserved,
        "total_mass": total,
        "score": score,
    }
    repo["extractions"].append(result)
    return {"repo_id": repo_id, **result}


@app.get("/repos/{repo_id}/report")
async def report(repo_id: str):
    repo = REPOS.get(repo_id)
    if not repo:
        return {"error": "repo not found"}

    detected = set()
    for ex in repo["extractions"]:
        detected.add(ex["target"])
    dm = set(repo["dark_matter"])
    tp = len(detected & dm)
    fp = len(detected - dm)
    fn = len(dm - detected)
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    safety = 1.0 - sum(e.get("test_failures", 0) * 0.05 for e in repo["extractions"])
    safety = max(0.0, safety)
    grade = "A" if f1 > 0.9 else "B" if f1 > 0.7 else "C" if f1 > 0.5 else "D"
    return {
        "repo_id": repo_id,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision, 2),
        "recall": round(recall, 2),
        "f1": round(f1, 2),
        "extraction_safety": round(safety, 2),
        "grade": grade,
    }
