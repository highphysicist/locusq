# Benchmarking protocol

The benchmark harness separates measured classical time from analytic quantum
resource estimates. Those quantities must not be plotted as if they were wall
clock measurements from comparable hardware.

Run:

```bash
python benchmarks/benchmark_search.py --population 100000 --matches 100 --repeats 5
```

Every reported quantum experiment should include:

1. population size and number or estimate of matches;
2. output contract (one, count, top-k, aggregate, or enumeration);
3. access model and data-loading cost;
4. predicate, uncomputation, verification, transfer, and output costs;
5. logical qubits, oracle calls, circuit depth if available, and confidence;
6. classical baselines, hardware, software versions, and random seeds.

The initial harness is deliberately conservative. It is a foundation for later
backend-specific benchmarking, not evidence of practical quantum advantage.
