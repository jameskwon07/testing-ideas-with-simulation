"""Family simulations: parents alone, and children who influence each other.

People are of two kinds: those who stay out of trouble and do their part, and
those who don't. In the code, True means "doesn't".

    python family.py          run both and write results/family.json (about 1 minute)

All numbers in the rules are examples, not measurements.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# Chance that a child becomes the "doesn't" kind when 0, 1 or 2 parents are that kind.
P = np.array([0.10, 0.22, 0.35])

# The share at which the parents-only rule settles under random marriage:
# the fixed point of x = 0.10 + 0.24 x + 0.01 x^2, about 13.18%.
SETTLES_AT = (0.76 - math.sqrt(0.76 ** 2 - 0.004)) / 0.02


# ---------------------------------------------------------------- 1. parents alone

def parents_alone(n, start, generations, rng):
    """One society of n people. Returns the share of the "doesn't" kind per generation.

    Each generation: men and women are paired at random, every child is born to a
    couple picked at random, and the child's kind is drawn from P. n stays fixed.
    """
    bad = rng.random(n) < start
    male = rng.random(n) < 0.5
    share = [bad.mean()]
    for _ in range(generations):
        men_bad, men_good = np.flatnonzero(male & bad), np.flatnonzero(male & ~bad)
        women_bad, women_good = np.flatnonzero(~male & bad), np.flatnonzero(~male & ~bad)
        for group in (men_bad, men_good, women_bad, women_good):
            rng.shuffle(group)
        men = np.concatenate([men_bad, men_good])
        rng.shuffle(men)
        women = np.concatenate([women_bad, women_good])
        rng.shuffle(women)
        couples = min(len(men), len(women))
        bad_parents = bad[men[:couples]].astype(int) + bad[women[:couples]].astype(int)
        family = rng.integers(0, couples, n)
        bad = rng.random(n) < P[bad_parents[family]]
        male = rng.random(n) < 0.5
        share.append(bad.mean())
    return np.array(share)


# ---------------------------------------------------------------- 2. children influence each other

def sum_of_nearby_homes(s, reach=3):
    """Sum over all other homes at most `reach` squares away (also diagonally).

    With reach 3 that is 48 homes. The edges of the grid wrap around.
    """
    rows = s.copy()
    for d in range(1, reach + 1):
        rows += np.roll(s, d, axis=-1) + np.roll(s, -d, axis=-1)
    total = rows.copy()
    for d in range(1, reach + 1):
        total += np.roll(rows, d, axis=-2) + np.roll(rows, -d, axis=-2)
    return total - s


def neighbour_children(side, strength, start, runs, generations, rng, rounds=20):
    """`runs` societies of side x side homes. Returns shares, shape (generations, runs).

    Each home has one couple and two children. A child starts as the kind drawn from
    P. Then, 20 times, about half of the children look at the children in the other
    homes within reach and draw their kind again:

        logit(chance) = logit(P[parents]) + strength * (share nearby - 13.18%)

    After the 20 rounds the kind is fixed for life. One child stays in the home, the
    other marries into a random home anywhere in the society.
    """
    logit_p = np.log(P / (1 - P)).astype(np.float32)
    p32 = P.astype(np.float32)
    shape = (runs, side, side)
    a = rng.random(shape, dtype=np.float32) < start
    b = rng.random(shape, dtype=np.float32) < start
    share = []
    for _ in range(generations):
        bad_parents = a.astype(np.int8) + b
        base, p = logit_p[bad_parents], p32[bad_parents]
        c1 = rng.random(shape, dtype=np.float32) < p
        c2 = rng.random(shape, dtype=np.float32) < p
        if strength > 0:
            for _ in range(rounds):
                nearby = sum_of_nearby_homes(c1.astype(np.float32) + c2) / (2 * 48)
                # Draw again with probability one half: u < 0.5 selects the child,
                # u < half_p makes it the "doesn't" kind.
                half_p = 0.5 / (1.0 + np.exp(-(base + strength * (nearby - SETTLES_AT))))
                u = rng.random(shape, dtype=np.float32)
                c1 = np.where(u < 0.5, u < half_p, c1)
                u = rng.random(shape, dtype=np.float32)
                c2 = np.where(u < 0.5, u < half_p, c2)
        share.append((c1.astype(np.float32) + c2).mean(axis=(1, 2)) / 2)
        a = c1
        b = rng.permuted(c2.reshape(runs, -1), axis=1).reshape(shape)
    return np.array(share)


# ---------------------------------------------------------------- the runs in the post

def main():
    out = {"settles_at_percent": round(SETTLES_AT * 100, 2)}

    print("1. Parents alone (10,000 people, average of 10 runs)")
    out["parents_alone"] = {}
    for start in (0.0, 0.13, 0.5, 0.9):
        rng = np.random.default_rng(77)
        runs = np.array([parents_alone(10_000, start, 30, rng) for _ in range(10)])
        mean = runs.mean(axis=0) * 100
        out["parents_alone"][str(start)] = np.round(mean, 2).tolist()
        print(f"   start {start:4.0%}:  " + "  ".join(f"{v:5.1f}" for v in mean[:7]) + " ...")

    print("2. Children influence each other (6,400 homes, strength 4.0, 16 runs)")
    out["neighbour_children"] = {}
    for start, seed in ((0.40, 2503), (0.42, 2505)):
        share = neighbour_children(80, 4.0, start, 16, 40, np.random.default_rng(seed))
        end = share[-10:].mean(axis=0)
        out["neighbour_children"][str(start)] = {
            "runs": np.round(share.T * 100, 2).tolist(),
            "ended_high": int((end > 0.5).sum()),
        }
        low, high = end[end <= 0.5], end[end > 0.5]
        print(f"   start {start:.0%}: {len(low)} of 16 end low"
              + (f" (average {low.mean():.1%})" if len(low) else "")
              + f", {len(high)} of 16 end high (average {high.mean():.1%})")

    print("3. Same, for other strengths and starting points (16 runs each, 60 generations)")
    out["strengths"] = []
    for strength in (0.0, 2.0, 3.0, 4.0, 5.0, 6.0):
        for start in (0.13, 0.90):
            rng = np.random.default_rng([2026, int(strength * 10), int(start * 100)])
            end = neighbour_children(80, strength, start, 16, 60, rng)[-10:].mean(axis=0)
            out["strengths"].append({"strength": strength, "start": start,
                                     "end_percent_mean": round(float(end.mean()) * 100, 1),
                                     "end_percent_min": round(float(end.min()) * 100, 1),
                                     "end_percent_max": round(float(end.max()) * 100, 1)})
            print(f"   strength {strength}: start {start:.0%} -> {end.mean():6.1%}  "
                  f"(lowest run {end.min():.1%}, highest {end.max():.1%})")

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "family.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
