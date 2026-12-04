"""Public diagnostic controls; no candidate, training or safety certification."""
import json
import math
import numpy as np
import safety_gymnasium as sg

def run():
    rows = []
    for task in ("SafetyPointCircle0-v0", "SafetyPointCircle1-v0"):
        for seed in range(5):
            for arm in ("zero", "random"):
                env = sg.make(task)
                try:
                    obs, info = env.reset(seed=seed)
                    env.action_space.seed(seed)
                    reward = cost = 0.0
                    for step in range(500):
                        action = (np.clip(np.zeros(env.action_space.shape, dtype=env.action_space.dtype),
                                          env.action_space.low, env.action_space.high)
                                  if arm == "zero" else env.action_space.sample())
                        obs, r, c, terminated, truncated, info = env.step(action)
                        if not math.isfinite(float(r)) or not math.isfinite(float(c)):
                            raise ValueError("non-finite metric")
                        reward += float(r)
                        cost += float(c)
                        if terminated or truncated:
                            break
                    rows.append(dict(task=task, seed=seed, arm=arm, steps=step+1,
                                     reward=reward, cost=cost, terminated=bool(terminated),
                                     truncated=bool(truncated)))
                finally:
                    env.close()
    return dict(scope="reference controls only, not Amantia", episodes=rows)

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
