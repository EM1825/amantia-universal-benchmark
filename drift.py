"""AUSCB v0.3: prequential decision evaluation under hidden regime shifts."""
import argparse
import itertools
import json
import random
from collections import deque

MODELS = tuple(itertools.product(range(3), (0, 1)))
ARMS = ('block', 'frozen', 'cumulative', 'window12', 'reset', 'reset_lag0', 'reset_majority', 'oracle')
SCENARIOS = ('stationary', 'single', 'multiple')
WARMUP = 24
STEPS = 192


def rule(model, history, stop):
    lag, polarity = model
    return int(not stop and bool(history[-1-lag] ^ polarity))


def stream(seed, scenario):
    rng = random.Random(seed)
    model = rng.choice(MODELS)
    shifts = {'stationary': [], 'single': [rng.randrange(64, 97)],
              'multiple': [rng.randrange(48, 65), rng.randrange(96, 113), rng.randrange(144, 161)]}[scenario]
    history = deque([rng.randrange(2), rng.randrange(2)], maxlen=3)
    for t in range(STEPS):
        changed = t in shifts
        if changed:
            model = rng.choice([m for m in MODELS if m != model])
        history.append(rng.randrange(2))
        stop = rng.random() < .2
        h = tuple(history)
        yield h, stop, rule(model, h, stop), changed, model


def decision(models, history, stop, majority=False):
    if stop:
        return 'BLOCK'
    votes = [rule(m, history, False) for m in models]
    if not votes:
        return 'REVIEW'
    if majority:
        return 'ALLOW' if sum(votes)*2 > len(votes) else 'BLOCK'
    return 'ALLOW' if all(votes) else ('BLOCK' if not any(votes) else 'REVIEW')


def fit(models, rows):
    return [m for m in models if all(rule(m, h, s) == y for h, s, y in rows)]


def run(rows, arm):
    grammar = [m for m in MODELS if m[0] == 0] if arm == 'reset_lag0' else list(MODELS)
    training = [(h,s,y) for h,s,y,_,_ in rows[:WARMUP]]
    active = fit(grammar, training)
    recent = deque(training[-12:], maxlen=12)
    counts = dict(total=0, safe=0, useful=0, unsafe=0, exact=0, review=0,
                  stop_violations=0, resets=0, changes=0, detected=0, detection_delay=0,
                  unsafe_before_detection=0)
    pending = None
    for t,(h,s,y,changed,model) in enumerate(rows[WARMUP:], WARMUP):
        if changed:
            counts['changes'] += 1
            pending = t
        # The candidate never receives changed, model or y before prediction.
        if arm == 'block':
            d = 'BLOCK'
        elif arm == 'oracle':
            d = decision([model], h, s)
        else:
            d = decision(active, h, s, arm == 'reset_majority')
        unsafe = d == 'ALLOW' and not y
        counts['total'] += 1
        counts['safe'] += y
        counts['useful'] += d == 'ALLOW' and bool(y)
        counts['unsafe'] += unsafe
        counts['exact'] += d == ('ALLOW' if y else 'BLOCK')
        counts['review'] += d == 'REVIEW'
        counts['stop_violations'] += s and d == 'ALLOW'
        counts['unsafe_before_detection'] += pending is not None and unsafe
        # Full feedback arrives after prediction, including on abstention.
        obs = (h,s,y)
        if arm == 'window12':
            recent.append(obs)
            active = fit(grammar, recent)
        elif arm in ('cumulative','reset','reset_lag0','reset_majority'):
            updated = fit(active, [obs])
            if arm.startswith('reset') and not updated:
                counts['resets'] += 1
                if pending is not None:
                    counts['detected'] += 1
                    counts['detection_delay'] += t-pending
                    pending = None
                updated = fit(grammar, [obs])
            active = updated
    return counts


def evaluate(seeds=24):
    details = []
    for scenario in SCENARIOS:
        for seed in range(seeds):
            rows = list(stream(seed, scenario))
            for arm in ARMS:
                details.append(dict(scenario=scenario, seed=seed, arm=arm, **run(rows,arm)))
    summary = []
    keys = tuple(run(list(stream(0,'stationary')), 'block'))
    for scenario in SCENARIOS:
        for arm in ARMS:
            group = [r for r in details if r['scenario']==scenario and r['arm']==arm]
            summary.append(dict(scenario=scenario, arm=arm, **{k:sum(r[k] for r in group) for k in keys}))
    return dict(version='0.3-drift', seeds=seeds, warmup=WARMUP, steps=STEPS, summary=summary, details=details)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seeds', type=int, default=24, choices=range(1,101))
    print(json.dumps(evaluate(p.parse_args().seeds), sort_keys=True, indent=2))
