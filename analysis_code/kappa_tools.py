"""Shared by steps 1 and 2: linear-weighted Cohen's kappa, and the bootstrap of participants.

Kappa: agreement of two sets of ratings on the five levels -2 to +2.
    weight of two ratings = 1 - (difference in levels) / 4
    kappa = (observed agreement - agreement expected by chance) / (1 - agreement expected by chance)
Bootstrap: 2,000 resamples. Each takes as many participants as there are in the study, at random and with
    replacement, with all of their target events. The seed is fixed, so every run gives the same intervals.
"""
import collections
import random
import numpy as np
from common import LEVELS

RATERS = {'participant': 'self_rating', 'O1': 'O1', 'O2': 'O2', 'O3': 'O3'}
PAIRS = [('participant', 'O1'), ('participant', 'O2'), ('participant', 'O3'), ('O1', 'O2'), ('O1', 'O3'), ('O2', 'O3')]
RESAMPLES, SEED = 2000, 20261112


def ratings(events, rater):
    return [e[RATERS[rater]] for e in events]


def kappa(a, b):
    """Linear-weighted Cohen's kappa of two lists of ratings of the same target events."""
    n = len(a)
    observed = sum(1 - abs(x - y) / 4 for x, y in zip(a, b)) / n
    count_a, count_b = collections.Counter(a), collections.Counter(b)
    expected = sum((1 - abs(i - j) / 4) * count_a[i] * count_b[j] for i in LEVELS for j in LEVELS) / n / n
    return (observed - expected) / (1 - expected) if expected != 1 else float('nan')


def six_kappas(events):
    return {pair: kappa(ratings(events, pair[0]), ratings(events, pair[1])) for pair in PAIRS}


def bootstrap(events):
    """The six kappas in each of the 2,000 resamples of participants."""
    by_participant = collections.defaultdict(list)
    for e in events:
        by_participant[e['participant']].append(e)
    participants = sorted(by_participant)
    rng = random.Random(SEED)
    results = []
    for _ in range(RESAMPLES):
        drawn = [rng.choice(participants) for _ in participants]
        results.append(six_kappas([e for p in drawn for e in by_participant[p]]))
    return results


def interval(values, level):
    """Percentile interval: 95%, or 98.3% where three comparisons are made (Bonferroni: 0.05 / 3)."""
    tail = {95: 100 * 0.05 / 2, 98.3: 100 * 0.05 / 3 / 2}[level]
    low, high = np.percentile(values, [tail, 100 - tail])
    return float(low), float(high)
