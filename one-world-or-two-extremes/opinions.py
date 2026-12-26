"""Opinion simulation: one world or two extremes.

200 people, each with an opinion from 0 to 100 and a camp (A or B) that never changes.

    python opinions.py        run everything and write results/opinions.json (about 1 minute)

All numbers in the rules are examples, not measurements.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

PEOPLE = 200
MOVE_CLOSER = 0.2     # in a meeting, each person moves 20% of the way to the other
LEAN = 0.1            # and may lean further out by 10% of the distance to the reference
SORTED = 0.8          # share of people paired within their own camp; the rest pair at random


def random_streams(seed):
    """Separate random streams for the start, the pairing and the camps."""
    children = np.random.SeedSequence([20261224, seed, PEOPLE, 0]).spawn(21)
    return tuple(np.random.default_rng(children[i]) for i in (0, 1, 14))


def make_people(worlds, rng_start, rng_camp):
    """Opinions start around 50 (sd 15). Camps are only weakly tied to opinions (0.2)."""
    x = np.clip(rng_start.normal(50.0, 15.0, (worlds, PEOPLE)), 0.0, 100.0)
    z = (x - x.mean(1, keepdims=True)) / x.std(1, keepdims=True)
    hidden = 0.2 * z + np.sqrt(1 - 0.2 ** 2) * rng_camp.standard_normal(z.shape)
    return x, (hidden > 0).astype(float)


def pair_up(camp, sorted_share, rng):
    """Order of people such that person i meets person i + 100.

    Everyone is shuffled. The first `sorted_share` of them are lined up by camp and
    paired with the person next to them; the others are paired as they come. With
    sorted_share 0.8, about 90% of all meetings are within one camp.
    """
    worlds = camp.shape[0]
    order = rng.permuted(np.tile(np.arange(PEOPLE), (worlds, 1)), axis=1)
    m = 2 * int(round(sorted_share * PEOPLE / 2))
    if m == 0:
        return order
    first, rest = order[:, :m], order[:, m:]
    by_camp = np.argsort(np.take_along_axis(camp > 0.5, first, 1), axis=1, kind="stable")
    first = np.take_along_axis(first, by_camp, 1)
    k = (PEOPLE - m) // 2
    return np.concatenate([first[:, 0::2], rest[:, :k], first[:, 1::2], rest[:, k:]], axis=1)


def lean_from_middle(xa, xb, camp_a, camp_b, mean_a, mean_b):
    """ONE WORLD. Two people on the same side of 50 both lean further away from 50."""
    same_side = (xa - 50.0) * (xb - 50.0) > 0
    return LEAN * (0.5 * (xa + xb) - 50.0) * same_side


def lean_from_other_camp(xa, xb, camp_a, camp_b, mean_a, mean_b):
    """TWO EXTREMES. Two people of the same camp both lean further away from the other
    camp's average, provided both already stand on their own camp's side of it."""
    in_b = camp_a > 0.5
    other = np.where(in_b, mean_a, mean_b)
    own = np.where(in_b, mean_b, mean_a)
    direction = own - other
    own_side = ((xa - other) * direction > 0) & ((xb - other) * direction > 0)
    return LEAN * (0.5 * (xa + xb) - other) * ((camp_a == camp_b) & own_side)


def simulate(lean, sorted_share, steps, worlds, seed, keep_first_world=()):
    """Returns final opinions and camps, plus snapshots of the first world."""
    rng_start, rng_pair, rng_camp = random_streams(seed)
    x, camp = make_people(worlds, rng_start, rng_camp)
    h = PEOPLE // 2
    snapshots = {0: (x[0].copy(), None)} if 0 in keep_first_world else {}
    for t in range(1, steps + 1):
        n_b = camp.sum(1, keepdims=True)
        mean_b = (x * camp).sum(1, keepdims=True) / np.maximum(n_b, 1.0)
        mean_a = (x * (1.0 - camp)).sum(1, keepdims=True) / np.maximum(PEOPLE - n_b, 1.0)
        order = pair_up(camp, sorted_share, rng_pair)
        x = np.take_along_axis(x, order, 1)
        camp = np.take_along_axis(camp, order, 1)
        xa, xb, ca, cb = x[:, :h], x[:, h:], camp[:, :h], camp[:, h:]
        closer = MOVE_CLOSER * (xb - xa)
        out = lean(xa, xb, ca, cb, mean_a, mean_b)
        x = np.clip(np.concatenate([xa + closer + out, xb - closer + out], axis=1), 0.0, 100.0)
        if t in keep_first_world:
            snapshots[t] = (x[0].copy(), camp[0].copy())
    return x, camp, snapshots


def ending(x, camp):
    """How one world ended."""
    a, b = x[camp < 0.5].mean(), x[camp > 0.5].mean()
    if (x >= 90).all() or (x <= 10).all():
        return "one extreme"            # everyone within 10 points of the same end
    if min(a, b) <= 10 and max(a, b) >= 90:
        return "two extremes"           # camp averages within 10 points of opposite ends
    if ((x >= 40) & (x <= 60)).all():
        return "middle"                 # everyone between 40 and 60
    return "other"


# Three batches of 30 worlds each. The seeds are arbitrary.
SEEDS = (681230379, 3611584059, 703177205)

CONDITIONS = (
    ("One world: lean away from 50, mostly own camp", lean_from_middle, SORTED),
    ("Two extremes: lean away from the other camp, mostly own camp", lean_from_other_camp, SORTED),
    ("Lean away from the other camp, random meetings", lean_from_other_camp, 0.0),
    ("Lean away from 50, random meetings", lean_from_middle, 0.0),
)


def main():
    out = {"endings": [], "first_100_steps": {}}
    for name, lean, sorted_share in CONDITIONS:
        count = {"one extreme": 0, "two extremes": 0, "middle": 0, "other": 0}
        for seed in SEEDS:
            x, camp, _ = simulate(lean, sorted_share, 10_000, 30, seed)
            for w in range(30):
                count[ending(x[w], camp[w])] += 1
        out["endings"].append({"condition": name, "worlds": 90, **count})
        print(f"{name}\n   " + ", ".join(f"{k}: {v}" for k, v in count.items()) + "  (of 90)")

    times = tuple(range(0, 101, 4))
    for key, lean in (("one world", lean_from_middle), ("two extremes", lean_from_other_camp)):
        _, _, snaps = simulate(lean, SORTED, 100, 30, SEEDS[0], keep_first_world=times)
        out["first_100_steps"][key] = [
            {"step": t, "opinions": np.round(snaps[t][0], 2).tolist(),
             "camps": None if snaps[t][1] is None else snaps[t][1].astype(int).tolist()} for t in times]

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "opinions.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
