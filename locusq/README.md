# LocusQ

LocusQ is a research-grade Python platform for locating useful information and
planning classical, quantum, or hybrid searches without hiding data-loading,
oracle, verification, or output costs.

It combines a persistent **localization index** with output-aware planning,
reference search/counting kernels, resource models, and four application packs:

1. computer science, databases, ML, and agent memory;
2. biology, medicine, biomedical data, and genomics;
3. defensive security and privacy-conscious event analysis;
4. 2D/3D computer vision, correspondence, registration, and rendering.

The package is executable on an ordinary computer. Quantum routines have exact
small-state simulation and analytic resource estimates; optional Qiskit circuit
generation is isolated behind a backend. No benchmark is described as quantum
advantage unless setup, access, oracle, verification, and materialization costs
are included.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
locusq demo
locusq plan --size 1000000 --matches 100 --outputs 5
```

## Architecture

```mermaid
flowchart TD
    Q[Query and output contract] --> L[Localization index]
    L --> P[Cost-aware planner]
    P --> C[Classical kernels]
    P --> G[Quantum kernels]
    P --> H[Hybrid surrogate + verifier]
    C --> R[Measured result]
    G --> R
    H --> R
    R --> U[Localization update]
    U --> L
```

```mermaid
flowchart LR
    Core[Core contracts and planner] --> CS[CS and agents]
    Core --> Bio[Biomed and genomics]
    Core --> Sec[Defensive security]
    Core --> CV[2D and 3D vision]
    Core --> Backends[Simulator / Qiskit / estimators]
```

## What is new here

The individual primitives—linear scan, Grover search, quantum counting, and
nearest-neighbour search—are not new. LocusQ's research object is their
composition around a persistent map of *where matching mass is concentrated*,
with explicit output semantics and a planner that is allowed to reject quantum
execution when a classical method wins.

See [the architecture](docs/architecture.md), [algorithm assumptions](docs/algorithms.md),
and [research roadmap](docs/roadmap.md).

For reproducible performance work, use the [benchmarking protocol](docs/benchmarking.md).

## Status

This is an alpha research prototype, not a clinical device, surveillance
product, safety system, or proof of practical quantum advantage. Security and
medical adapters operate on synthetic or user-supplied data and require human
review for consequential use.

## Licensing

No public license has been selected yet. See [the release checklist](docs/release.md)
before publishing or accepting external contributions.


### Correctness upgrade (unreleased)

See [architecture, assumptions and migration](docs/upgrade.md). Run `PYTHONPATH=src python -m pytest -q` and `PYTHONPATH=src python benchmarks/benchmark_search.py`. Quantum plans are conditional on explicit coherent access; simulations are not QPU measurements.
