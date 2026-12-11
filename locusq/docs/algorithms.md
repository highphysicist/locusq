# Algorithms and assumptions

## Grover analysis

For `M` marked elements among `N`, the analytic backend uses

`theta = asin(sqrt(M / N))`

and models the success probability after `r` iterations as

`sin((2r + 1) theta)^2`.

The implementation does not claim that a classical array can be queried in
superposition. A `CLASSICAL_MEMORY` access model charges linear loading in the
planner. `QROM`, `QRAM`, `GENERATED`, and `COMPRESSED` are explicit assumptions.

## Multiple results

All-result enumeration uses an `O(sqrt(NM))` query bound and separately charges
for materializing `M` outputs. Sampling, counting, top-k, and enumeration are
different output contracts.

## Amplitude estimation

The current planner uses a conservative additive-error resource model. It is
not yet a circuit-level implementation. Backend-specific constants and failure
probabilities belong in future estimator plugins.

## Surrogate amplification

A cheap predicate proposes candidates and an expensive predicate verifies them.
The reference implementation is classical but records the modeled quantum
candidate-query count. It is the executable specification for later coherent
surrogate oracles.

## Numerical algorithms

Vision implementations prioritize transparency and deterministic tests. They
are references, not replacements for OpenCV, FAISS, PCL, or production renderers.

