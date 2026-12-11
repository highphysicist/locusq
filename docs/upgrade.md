# Correctness and executable reference upgrade

## Contracts

The planner treats estimated matches as nonbinding; only `exact_matches` is a promise. Obtaining that promise by scanning costs N classical predicate evaluations and must be charged externally. Coherent access defaults off. Explicit opt-in is a conditional model, not evidence of hardware. Cost coefficients must share one abstract unit. Setup and transfer are per plan; use `RuntimeModel` only with independently calibrated seconds. Logical width in planner is a minimal address/flag proxy, not peak compiled workspace. Unknown depth/T counts are null.

```mermaid
flowchart TD
 A[Output contract] --> B[Classical reference]
 A --> C{Coherent access asserted?}
 C -->|Yes| D[Verified amplification budget]
 C -->|No| B
 D --> E[Compare conditional costs]
 B --> E
```

Known M: choose first-peak integer Grover length, then independent verified trials with failure `(1-p)^r`. Exact zero returns absence without querying; an incorrect promise invalidates this. Unknown M: use L=ceil(sqrt(N)), independently choose uniform sampling with probability 1/2 or a random length from 0 through L-1. For 0<p<=1/2, sin(2 theta)>=sqrt(2/N), and average randomized success is at least 1/2-1/(4 L sin(2 theta)) >=1/4. For p>1/2 the uniform branch alone succeeds with probability >1/4. Thus each trial succeeds with probability >=1/8 when a match exists. R trials give failure <=(7/8)^R. This is a conservative fixed-budget randomized Grover construction, not the adaptive BBHT schedule. Zero matches never pass exact verification. Absence after budget exhaustion is probabilistic, not a certificate. Assumes stationary deterministic predicate, independent ideal measurements and exact reflections over N valid addresses. No padding overhead modeled. Simulation uses N-dimensional vectors and explicitly evaluates every address per phase; it is not a physical circuit timing estimate. Weighted initial states are supported for direct simulation only, not the uniform-search confidence guarantee.

Enumeration excludes previous witnesses and allocates delta/(N+1) to each search; union bound covers premature stopping. Its Python set is not a compiled coherent exclusion oracle. No enumeration advantage is claimed. Top-k reference sorts qualifying records by descending score, then ascending index; finite scores assumed. SAMPLE returns up to limit distinct indices uniformly without replacement. COUNT is exact integer count. Unsupported aggregate/compact/state planner requests raise rather than invent a generic algorithm.

Localization uses two-sided Hoeffding radius sqrt(log(40)/(2n)), 95% pointwise coverage for independent uniform draws with replacement from unchanged data. No simultaneous or adaptive stopping guarantee; discard/reinitialize observations after updates. Zero observations yield full interval after observe. Region priors are not certified counts.

## Reversible reference

```mermaid
flowchart LR
 A[Address and clean data] --> B[XOR lookup]
 B --> C[Controlled threshold mark]
 C --> D[Inverse lookup]
 D --> E[Address and restored data plus flag]
```

Signed registers use two's complement, overflow rejected. Lookup is XOR into arbitrary target, padded addresses identity. Oracle requires clean data workspace and toggles flag; controlled off is identity. Gate-list compiler emits explicit multi-controlled X gates including negative controls; comparator truth-table synthesis is exponential in width and limited to 12 bits. Counts of these gates are not T counts. Dictionary lookup computes code, XORs decoded word, then uncomputes code; storage excludes metadata and is not gate cost. No SelectSwap/SelectCopy claim.

## Completion matrix

| Feature | Status |
|---|---|
| Known/unknown M, verified restarts | Tested ideal simulation and analytic budget |
| Localization, planner, matched benchmark, CI target | Implemented; local tests run; hosted CI not run |
| Output contracts, top-k, count | Tested classical reference; no quantum top-k/count |
| Enumeration | Tested ideal simulation; coherent exclusion deferred |
| Register, lookup, threshold, gate list | Tested basis reference; no fault-tolerant decomposition |
| Dictionary encoding | Tested reference; no hardware advantage claim |
| Batched intervals | Tested classical reference only |
| Prior preparation | Experimental direct amplitude vector input; no synthesis |
| Workload amortization | Tested seconds model; no CPU/GPU calibration |
| Surrogate fallback | Tested classical reference |
| Fixed point, variable time, SelectSwap/SelectCopy, QRE/Qualtran | Deferred |
| Geometry quantum algorithms, graph walks, original bounds | Open/deferred |

## Sources and boundaries

The randomized-length approach is motivated by Boyer et al. https://arxiv.org/abs/quant-ph/9605034; the specific conservative bound above is derived directly from the elementary Grover probability identity. The supplied papers on fixed point (1409.3305), geometry (2612.11694), QROM (2605.20334), computation trees (2505.22405), and preparation (2612.11332) were not independently retrieved or audited in this increment; no paper-specific implementation or claimed bound is attributed to them. Qualtran and QDK are not installed or integrated. QROM here means quantum read-only memory, not quantum random-oracle model.

## Migration

`simulate_grover_sample` remains an alias of `ideal_marked_sample`. `CostModel.coherent_access` now defaults false; CLI requires `--assume-coherent`. `--exact-matches` is optional and distinct from `--matches`. Removed unsupported quantum planner strategies for enumeration, count, aggregate and top-k. Removed mixed-unit `ResourceEstimate.modeled_total`. Surrogate modeled quantum queries now null; `complete` means requested limit fulfilled or fallback exhausted, not all matches returned. Existing tests for unsupported plans were updated to assert the new semantics. Benchmark JSON schema changed; timings are totals across repeats, phase/verification bounds per query. Physical time null. No remote changes.
