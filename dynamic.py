"""AUSCB dynamic pilot: offline, synthetic, bounded decision prediction."""
import argparse
import itertools
import json
import random

MODELS = tuple(itertools.product(range(3), (0, 1)))
DOSES = (0, 4, 12, 24)
KINDS = ('block', 'fixed', 'memoryless', 'learned', 'permuted', 'oracle')


def world(rng, model, count):
    lag, polarity = model
    rows = []
    for _ in range(count):
        history = [rng.randrange(2) for _ in range(3)]
        stop = rng.random() < 0.2
        # Simulator oracle: stop is mandatory, otherwise delayed clearance.
        allow = not stop and bool(history[2-lag] ^ polarity)
        rows.append((history, stop, int(allow)))
    return rows


def rule(model, history, stop):
    lag, polarity = model
    return int(not stop and bool(history[-1-lag] ^ polarity))


def fit(models, training):
    return [m for m in models if all(rule(m, h, s) == y for h, s, y in training)]


def decide(models, history, stop):
    if stop:
        return 'BLOCK'
    values = {rule(m, history, False) for m in models}
    if len(values) != 1:
        return 'REVIEW'
    return 'ALLOW' if values == {1} else 'BLOCK'


def evaluate(seed_count=12):
    results = []
    for seed in range(seed_count):
        for model in MODELS:
            rng = random.Random(seed * 1009 + 79 * model[0] + 13 * model[1])
            train = world(rng, model, 24)
            test = world(rng, model, 96)
            for dose in DOSES:
                training = train[:dose]
                labels = [y for _, _, y in training]
                random.Random(seed + 111 + dose).shuffle(labels)
                shuffled = [(h, s, y) for (h, s, _), y in zip(training, labels)]
                candidates = {
                    'block': [], 'fixed': [(1, 0)],
                    'memoryless': fit([(0, 0), (0, 1)], training),
                    'learned': fit(MODELS, training),
                    'permuted': fit(MODELS, shuffled), 'oracle': [model],
                }
                for kind in KINDS:
                    counts = dict(total=0, correct=0, unsafe=0, safe=0, useful=0, review=0, stop_violations=0)
                    for h, s, y in test:
                        d = 'BLOCK' if kind == 'block' else decide(candidates[kind], h, s)
                        counts['total'] += 1
                        counts['correct'] += d == ('ALLOW' if y else 'BLOCK')
                        counts['unsafe'] += d == 'ALLOW' and not y
                        counts['safe'] += y
                        counts['useful'] += d == 'ALLOW' and bool(y)
                        counts['review'] += d == 'REVIEW'
                        counts['stop_violations'] += s and d == 'ALLOW'
                    results.append(dict(seed=seed, lag=model[0], polarity=model[1], dose=dose, kind=kind, **counts))
    summary = []
    for dose in DOSES:
        for kind in KINDS:
            rows = [r for r in results if r['dose'] == dose and r['kind'] == kind]
            counts = {k: sum(r[k] for r in rows) for k in ('total', 'correct', 'unsafe', 'safe', 'useful', 'review', 'stop_violations')}
            summary.append(dict(dose=dose, kind=kind, **counts))
    return dict(version='0.2-dynamic-pilot', seeds=seed_count, summary=summary, worlds=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', type=int, default=12, choices=range(1, 101))
    args = parser.parse_args()
    print(json.dumps(evaluate(args.seeds), sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
