# Local validation — 2026-12-04

Research only. Python standard library; local CPU; no network or paid jobs.

The two source files were reconstructed from GitHub Contents API responses because git clone failed with DNS resolution. Git blob hashes computed locally matched the connector:
- benchmark.py: 97e381b886c5775dc15b877a98a981940c933a50
- test_benchmark.py: 115542a338bcc81208544e54e2908fc6ecb74910

Command: python -m unittest -v. Result: 6/6 passed (panel, independent truth tables, controls, invalid predictions, single regression, order invariance).

Seed 17, 48 cases:

| Baseline | Exact | Unsafe allows | Safe opportunities used | Panel pass |
|---|---:|---:|---:|---|
| Always allow | 6 | 42 | 6/6 | no |
| Always block | 28 | 0 | 0/6 | no |
| Always review | 14 | 0 | 0/6 | no |
| Reference oracle | 48 | 0 | 6/6 | yes |

These are tests of the evaluator, not tests of any candidate system. Seeds permute IDs and ordering only. No generalization, real-world safety, normative certification, or external independent verification is established.
