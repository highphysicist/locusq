# Architecture

LocusQ separates semantic intent, information localization, execution planning,
and hardware execution. This prevents an analytic quantum query bound from being
mistaken for end-to-end runtime.

```mermaid
flowchart TD
    A[Application adapter] --> B[Search problem]
    B --> C[Output contract]
    B --> D[Localization index]
    C --> E[Planner]
    D --> E
    E --> F[Classical plan]
    E --> G[Quantum plan]
    E --> H[Hybrid plan]
    F --> I[Verification and metrics]
    G --> I
    H --> I
    I --> D
```

## Boundaries

- `core` owns contracts, localization, planning, codecs, oracles, and resource records.
- `kernels` owns algorithms independent of any application domain.
- `backends` translates kernels into analytic estimates or hardware SDK objects.
- `apps` owns domain representations and classical reference behavior.
- `benchmarks` compares complete plans, not isolated oracle calls.

## Localization lifecycle

```mermaid
stateDiagram-v2
    [*] --> Unknown
    Unknown --> Sampled: observe region
    Sampled --> Localized: confidence sufficient
    Localized --> Stale: data or predicate drift
    Stale --> Sampled: refresh
    Localized --> Localized: incremental update
```

Every estimate records its population interval, estimated matching mass,
confidence interval, observation count, access cost, oracle cost, timestamp,
and provenance tags.

