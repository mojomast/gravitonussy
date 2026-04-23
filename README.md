# Graviton — Dark Matter Astrophysics for Code Archaeology

Detect invisible technical debt in procedurally-generated legacy repositories using six astrophysical detection paradigms.

## Overview

Graviton is a web application that models codebases as dynamical systems with invisible mass. It procedurally generates synthetic Python repositories with injected "dark matter" (dead code, zombie services, ghost variables) and lets you detect and excavate them using:

1. **Gravitational Lensing** — call-graph shear & convergence maps
2. **Galactic Rotation Curves** — activity vs. visible mass discrepancy
3. **CMB Anisotropies** — power spectrum of code metric fluctuations
4. **Weak Lensing** — mass reconstruction from test/doc shear
5. **BAO Standard Ruler** — structural resonance & correlation
6. **Event Horizons** — Schwarzschild radius & safe extraction

## Install

```bash
cd graviton
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

Run the web server:
```bash
uvicorn graviton.main:app --reload --port 8000
```

Open http://localhost:8000/ for the interactive dashboard.

Or use the API directly:
```bash
# Spawn a repository
curl -X POST http://localhost:8000/spawn -H "Content-Type: application/json" -d '{"modules":30,"dark_matter":8,"seed":42}'

# Run detections
curl -X POST http://localhost:8000/repos/<id>/lens
curl -X POST http://localhost:8000/repos/<id>/rotate
curl -X POST http://localhost:8000/repos/<id>/cmb
curl -X POST http://localhost:8000/repos/<id>/weak
curl -X POST http://localhost:8000/repos/<id>/bao
curl -X POST http://localhost:8000/repos/<id>/horizon

# Excavate a module
curl -X POST http://localhost:8000/repos/<id>/excavate -H "Content-Type: application/json" -d '{"target":"mod_00.py","mode":"evaporate"}'

# Get final report
curl http://localhost:8000/repos/<id>/report
```

## Tests

```bash
pytest tests/ -q
```

## Architecture

- `src/graviton/main.py` — FastAPI app & HTTP endpoints
- `src/graviton/repo_generator.py` — procedural repo spawn & dark matter injection
- `src/graviton/detectors/` — six astrophysical detection algorithms
- `templates/index.html` — interactive browser dashboard
