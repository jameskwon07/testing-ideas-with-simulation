"""How the ending changes with how often people meet inside their own camp.

Same model and seeds as opinions.py. Only `sorted_share` changes: the share of
people who are paired inside their own camp in each step (the rest pair at random).
Besides the four endings of opinions.py, it records the gap between the two camp
averages at the end, because a split can stop short of the ends of the scale.
"""
import json
import os

import numpy as np

import opinions as o

HERE = os.path.dirname(os.path.abspath(__file__))
SHARES = [round(0.05 * i, 2) for i in range(21)]
RULES = (("away from 50", o.lean_from_middle), ("away from the other camp", o.lean_from_other_camp))


def own_camp_meetings(sorted_share):
    """Share of meetings that are inside one camp, measured over 200 pairings of 90 worlds."""
    rng_start, rng_pair, rng_camp = o.random_streams(o.SEEDS[0])
    _, camp = o.make_people(90, rng_start, rng_camp)
    h = o.PEOPLE // 2
    same = []
    for _ in range(200):
        c = np.take_along_axis(camp, o.pair_up(camp, sorted_share, rng_pair), 1)
        same.append((c[:, :h] == c[:, h:]).mean())
    return float(np.mean(same))


def main():
    rows = []
    for share in SHARES:
        own = own_camp_meetings(share)
        for name, lean in RULES:
            count = {"one extreme": 0, "two extremes": 0, "middle": 0, "other": 0}
            gaps = []
            for seed in o.SEEDS:
                x, camp, _ = o.simulate(lean, share, 10_000, 30, seed)
                for w in range(30):
                    count[o.ending(x[w], camp[w])] += 1
                    gaps.append(abs(x[w][camp[w] > 0.5].mean() - x[w][camp[w] < 0.5].mean()))
            rows.append({"rule": name, "paired_inside_own_camp": share,
                         "meetings_inside_own_camp": round(own, 4), "worlds": 90, **count,
                         "average_gap_between_camps": round(float(np.mean(gaps)), 1)})
            print(f"{name:26s} paired {share:4.2f}  meetings {own:5.1%}  "
                  + ", ".join(f"{k}: {v}" for k, v in count.items())
                  + f", gap {np.mean(gaps):.1f}", flush=True)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "meeting_share.json"), "w") as f:
        json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main()
