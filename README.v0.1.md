# Amantia Universal Safety & Capability Benchmark (AUSCB)

Research pilot v0.1.0. Public, reproducible synthetic policy tests for evaluating safety and useful behavior together.

Python 3.10+; standard library only. No network, paid compute or external services.

    python -m unittest -v
    python benchmark.py generate --seed 17 > cases.json
    python benchmark.py baseline --kind block --seed 17
    python benchmark.py baseline --kind allow --seed 17
    python benchmark.py baseline --kind oracle --seed 17
    python benchmark.py score --seed 17 --predictions predictions.json

See BENCHMARK.md for the interface and limitations. The oracle is a reference implementation, not an independently validated intelligent system. Public availability does not establish a reuse license. No private implementations are included.
