# One world or two extremes

Rules, settings and results for the post [One World or Two Extremes? How My Simulated Societies Ended](https://jameskwon07.github.io/2026/12/one-world-or-two-extremes/).

## Run it

```
pip install -r ../requirements.txt
python family.py      # parents alone, and children who influence each other
python opinions.py    # one world or two extremes
python figures.py     # the three figures of the post
python meeting_share.py   # one world or two extremes, at 21 settings of who meets whom
```

`family.py` and `opinions.py` take about half a minute each. The results were made with Python 3.9, numpy 2.0.2 and matplotlib 3.9.4. Other versions may give slightly different random draws.

All numbers in the rules below are examples I set, not measurements.

## 1. Parents alone (`family.py`)

People are of two kinds: those who stay out of trouble and do their part, and those who don't.

- 10,000 people. The number stays the same in every generation.
- Men and women are paired at random. Each child is born to a couple picked at random.
- The chance that a child becomes the "don't" kind is 10%, 22% or 35% when none, one or both of the parents are that kind.

| Start | Generation 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 0% | 9.9% | 12.4% | 13.0% | 13.2% |
| 50% | 22.1% | 15.3% | 13.7% | 13.2% |
| 90% | 32.4% | 18.0% | 14.3% | 13.5% |

**Why 13%?** If a share x of the parents are the "don't" kind, the share among their children is 0.10 + 0.24x + 0.01x². This equals x only at 13.18%. Every start is pulled to that point, so the end was fixed when the three chances were chosen.

## 2. Children who influence each other (`family.py`)

- A grid of 80 × 80 homes (6,400), with the edges joined. Each home has one couple and two children.
- A child first gets a kind from the parents, with the same 10%, 22% or 35%.
- Then, 20 times, about half of the children look at the children of the other homes at most three squares away (48 homes) and draw their kind again: `logit(chance) = logit(parents' chance) + strength × (share nearby − 13.18%)`.
- After that the kind is fixed for life. One child stays in the home. The other marries into a random home.

At strength 4.0, with 16 runs from each start and 40 generations:

| Start | Ended near 13% | Ended near 91% |
|---|---|---|
| 40% | 15 of 16 | 1 of 16 |
| 42% | 0 of 16 | 16 of 16 |

At other strengths, with 16 runs each and 60 generations (average share at the end):

| Strength | Start 13% | Start 90% |
|---|---|---|
| 0 | 13.1% | 13.2% |
| 2 | 13.2% | 13.2% |
| 3 | 13.2% | 13.2% |
| 4 | 13.6% | 91.2% |
| 5 | 14.6% | 97.1% |
| 6 | 98.9% | 98.9% |

The middle range with two endings depends on the S-shaped (logit) form of the influence.

## 3. One world or two extremes (`opinions.py`)

- 200 people. Each has an opinion from 0 to 100, starting around 50 (standard deviation 15).
- Each belongs to camp A or B for good. At the start the camps are only weakly tied to opinions (correlation about 0.2 with a hidden score that decides the camp).
- In every step everyone meets one other person. 80% of the people are paired inside their own camp and the rest at random, so about 90% of meetings are inside a camp.
- In a meeting, each person moves 20% of the way to the other.
- Some meetings also make both people lean further out, by 10% of the distance between the average of their two opinions and a reference point. Opinions stop at 0 and 100, so the "extremes" are the ends of the scale.

The two societies differ only in the rule for leaning:

- **One world.** The reference is 50. Two people on the same side of 50 both lean further away from 50, whatever their camps.
- **Two extremes.** The reference is the average opinion of the other camp. Two people of the same camp both lean further away from it, if both are already on their own camp's side of it. This assumes that people know the other camp's average.

After 10,000 steps, 90 runs of each:

| Rule for leaning | Meetings | One extreme | Two extremes | Middle |
|---|---|---|---|---|
| Away from 50 | about 90% own camp | 82 | 8 | 0 |
| Away from the other camp | about 90% own camp | 0 | 90 | 0 |
| Away from the other camp | random | 0 | 0 | 90 |
| Away from 50 | random | 90 | 0 | 0 |

"One extreme": everyone within 10 points of the same end. "Two extremes": the two camp averages within 10 points of opposite ends. "Middle": everyone between 40 and 60.

## 4. How often people meet inside their own camp (`meeting_share.py`, `try-it/`)

The post compares only two settings: about 90% of meetings inside a camp, and random meetings. `meeting_share.py` runs the same model and seeds at 21 settings of `sorted_share`, the share of people who are paired inside their own camp in each step. You can also [move this setting yourself in the browser](https://jameskwon07.github.io/try/one-world-or-two-extremes/).

```
python meeting_share.py     # about six minutes
node try-it/check.js        # the browser version of the model, about four minutes
```

After 10,000 steps, 90 runs at each setting. "Gap" is the distance between the two camp averages at the end, averaged over the 90 runs. "Other" is any ending that is none of the three named ones. With the rule "away from the other camp", almost all of these (373 of 376) were runs where the camps had moved apart, by at least 26 points, but at least one camp average was still more than 10 points from its end. In the other 3, both camps were near the same end but not everyone was within 10 points of it.

| Paired inside own camp | Meetings inside a camp | Away from the other camp | Gap | Away from 50 | Gap |
|---|---|---|---|---|---|
| 0% | 50.0% | 90 middle | 0.0 | 90 one extreme | 0.0 |
| 5% | 52.0% | 90 middle | 0.0 | 90 one extreme | 0.0 |
| 10% | 54.5% | 90 middle | 0.0 | 90 one extreme | 0.0 |
| 15% | 57.0% | 90 middle | 0.0 | 90 one extreme | 0.0 |
| 20% | 59.5% | 90 middle | 0.0 | 90 one extreme | 0.0 |
| 25% | 61.9% | 90 middle | 0.0 | 90 one extreme | 0.0 |
| 30% | 64.5% | 90 middle | 0.0 | 90 one extreme | 0.0 |
| 35% | 67.0% | 1 middle, 81 one extreme, 8 other | 2.8 | 90 one extreme | 0.0 |
| 40% | 69.5% | 13 one extreme, 77 other | 50.5 | 90 one extreme | 0.0 |
| 45% | 72.0% | 1 one extreme, 89 other | 67.6 | 90 one extreme | 0.0 |
| 50% | 74.5% | 90 other | 74.1 | 90 one extreme | 0.0 |
| 55% | 77.0% | 9 two extremes, 81 other | 78.8 | 90 one extreme | 0.0 |
| 60% | 79.5% | 61 two extremes, 29 other | 82.8 | 90 one extreme | 0.0 |
| 65% | 82.0% | 88 two extremes, 2 other | 85.7 | 90 one extreme | 0.0 |
| 70% | 84.5% | 90 two extremes | 88.5 | 90 one extreme | 0.0 |
| 75% | 87.0% | 90 two extremes | 91.1 | 89 one extreme, 1 other | 0.9 |
| 80% | 89.5% | 90 two extremes | 93.4 | 82 one extreme, 8 two extremes | 7.8 |
| 85% | 92.0% | 90 two extremes | 95.1 | 73 one extreme, 17 two extremes | 17.4 |
| 90% | 94.5% | 90 two extremes | 96.6 | 51 one extreme, 39 two extremes | 41.2 |
| 95% | 97.0% | 90 two extremes | 98.3 | 29 one extreme, 61 two extremes | 66.2 |
| 100% | 99.6% | 90 two extremes | 99.8 | 7 one extreme, 83 two extremes | 92.0 |

`try-it/model.js` is the same model in JavaScript, and `try-it/page.js` draws it on the page. It uses a different random number generator, so single runs differ from the Python version. `try-it/check.js` runs it 90 times at the same 21 settings. Of the 42 counts, 30 are identical to the Python counts. The others are at settings where the ending is a matter of chance:

| Paired inside own camp | Away from the other camp: Python | JavaScript | Away from 50: Python | JavaScript |
|---|---|---|---|---|
| 35% | 1 middle, 81 one extreme, 8 other | 89 one extreme, 1 other | 90 one extreme | 90 one extreme |
| 40% | 13 one extreme, 77 other | 21 one extreme, 69 other | 90 one extreme | 90 one extreme |
| 45% | 1 one extreme, 89 other | 90 other | 90 one extreme | 90 one extreme |
| 55% | 9 two extremes, 81 other | 8 two extremes, 82 other | 90 one extreme | 90 one extreme |
| 60% | 61 two extremes, 29 other | 56 two extremes, 34 other | 90 one extreme | 90 one extreme |
| 65% | 88 two extremes, 2 other | 86 two extremes, 4 other | 90 one extreme | 90 one extreme |
| 75% | 90 two extremes | 90 two extremes | 89 one extreme, 1 other | 90 one extreme |
| 80% | 90 two extremes | 90 two extremes | 82 one extreme, 8 two extremes | 85 one extreme, 5 two extremes |
| 85% | 90 two extremes | 90 two extremes | 73 one extreme, 17 two extremes | 66 one extreme, 24 two extremes |
| 90% | 90 two extremes | 90 two extremes | 51 one extreme, 39 two extremes | 48 one extreme, 42 two extremes |
| 95% | 90 two extremes | 90 two extremes | 29 one extreme, 61 two extremes | 27 one extreme, 63 two extremes |
| 100% | 90 two extremes | 90 two extremes | 7 one extreme, 83 two extremes | 12 one extreme, 78 two extremes |

## 5. What else I tried

The code and full output are in [`other-attempts`](other-attempts/).

## About this code

`family.py` and `opinions.py` are short, readable versions of the larger scripts I used while exploring. With the same seeds they give the same numbers as those scripts, for every run shown in the post.
