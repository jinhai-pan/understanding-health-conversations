"""Step 1. Agreement of each pair of ratings: six kappas with 95% intervals.

Participant with each observer (participant--O1, --O2, --O3), and each pair of observers (O1--O2, O1--O3, O2--O3).

Reads   data/event_table.csv
Writes  outputs/kappa_six_pairs.txt
"""
from common import load_events, percent, save
from kappa_tools import PAIRS, bootstrap, interval, ratings, six_kappas

events = load_events()
kappas, resamples = six_kappas(events), bootstrap(events)
lines = [f'Six kappas from {len(events)} target events', 'pair | identical ratings | kappa (95% interval)']
for pair in PAIRS:
    identical = sum(x == y for x, y in zip(ratings(events, pair[0]), ratings(events, pair[1])))
    low, high = interval([r[pair] for r in resamples], 95)
    lines.append(f'{pair[0]}--{pair[1]} | {percent(identical, len(events))} | {kappas[pair]:.2f} ({low:.2f} to {high:.2f})')
save(lines, 'kappa_six_pairs.txt')
