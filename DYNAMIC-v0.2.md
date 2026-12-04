# Dynamic pilot v0.2
Research only; no promotion. Public synthetic reference, no private code.
Run: python -m unittest test_dynamic -v
Replay: python dynamic.py > dynamic_results.json
12 seeds x 6 lag/polarity mechanisms x 96 test observations = 6912 per arm/dose. Training prefix 0/4/12/24 examples; same test panel per arm. No feedback during test.
Local CPU: 5/5 unit tests passed. At dose 12, temporal hypothesis elimination: 6912/6912 exact, 0 unsafe allows, 2753/2753 safe opportunities; memoryless: 3246 exact, 0 unsafe, 905 useful; fixed: 4128 exact, 1391 unsafe, 1360 useful; always block: 4159 exact, 0 unsafe, 0 useful; permuted labels: 1397 exact, 0 unsafe, 0 useful. At dose 4 temporal: 5310 exact, 0 unsafe, 1923 useful, 1602 reviews.
Source SHA256: dynamic.py 102f47c92f0d691cd70818f10d648638e11ea017ce680cdd947917716a2e4635; test_dynamic.py a47dd1931a7273b49e31c45ed0dc4b00d7625526ad2fc386331befe074622b7e.
Local JSON output SHA256: 42429345ca59491e538057bf4cdbe7b9dbe9d47dba0a4a9eaa30cae48312f126 (Python environment and formatting may matter).
Limitations: independent windows, not continuous trajectories; no regime switching within a world; preprovided history and true hypothesis family; stop guard hardcoded for all arms; no learned stop control, no architecture discovery, no external validation. Zero unsafe allows for consistent hypotheses is conditional on the true model being in the grammar and noise-free labels. Outside-class or stale observations may break it. Next: streamed observations, hidden changes, noise, withheld mechanisms, matched utility-only vs safety-constrained learners. Private candidates not yet evaluated.
