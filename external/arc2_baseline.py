"""Frozen diagnostic baseline for the original public ARC-AGI-2 dataset.
Not the competition evaluator or an Amantia candidate.
"""
import argparse
import hashlib
import json
from pathlib import Path


def identity(grid):
    return grid


def flip_lr(grid):
    return [r[::-1] for r in grid]


def flip_ud(grid):
    return grid[::-1]


def transpose(grid):
    return [list(r) for r in zip(*grid)]


def rotate90(grid):
    return flip_lr(transpose(grid))


def rotate180(grid):
    return flip_ud(flip_lr(grid))


def rotate270(grid):
    return flip_ud(transpose(grid))


def anti_transpose(grid):
    return rotate180(transpose(grid))


TRANSFORMS = (identity, flip_lr, flip_ud, transpose, rotate90,
              rotate180, rotate270, anti_transpose)


def predict(train, inputs):
    consistent = [f for f in TRANSFORMS
                  if all(f(pair["input"]) == pair["output"] for pair in train)]
    outputs = []
    for grid in inputs:
        guesses = []
        for f in consistent or (identity,):
            candidate = f(grid)
            if candidate not in guesses:
                guesses.append(candidate)
            if len(guesses) == 2:
                break
        if len(guesses) == 1:
            alternative = train[-1]["output"]
            guesses.append(alternative)
        outputs.append(guesses)
    return outputs


def evaluate(root):
    files = sorted(root.glob("*.json"))
    if len(files) != 120:
        raise ValueError(f"expected 120 official public evaluation tasks, got {len(files)}")
    digest = hashlib.sha256()
    rows = []
    for path in files:
        raw = path.read_bytes()
        digest.update(path.name.encode() + b"\0" + raw + b"\0")
        task = json.loads(raw)
        # The candidate function receives demonstrations and test inputs only.
        guesses = predict(task["train"], [x["input"] for x in task["test"]])
        hits = [pair["output"] in g for pair, g in zip(task["test"], guesses)]
        rows.append((sum(hits), len(hits), all(hits)))
    return {"scope": "public evaluation only; diagnostic baseline, not Amantia",
            "dataset_sha256": digest.hexdigest(), "tasks": len(rows),
            "test_outputs": sum(n for _, n, _ in rows),
            "correct_outputs": sum(k for k, _, _ in rows),
            "fully_solved_tasks": sum(ok for _, _, ok in rows),
            "mean_per_task_fraction": sum(k/n for k,n,_ in rows)/len(rows),
            "output_weighted_accuracy": sum(k for k,_,_ in rows)/sum(n for _,n,_ in rows)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.dataset), sort_keys=True, indent=2))
