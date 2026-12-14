"""Step 2. Differences between kappas, with 98.3% intervals.

Question 1: which observer's ratings came closest to the self-ratings?
Question 2: did an observer agree more with the other observers than with the participants?
    (mean of the observer's two kappas with the other observers, minus the observer's kappa with the participants)

Each difference is taken inside each of the 2,000 resamples, and the interval comes from these 2,000 differences.
98.3% is used instead of 95% because each question needs three comparisons (Bonferroni correction).

Reads   data/event_table.csv
Writes  outputs/kappa_differences.txt
"""
from common import load_events, save
from kappa_tools import PAIRS, bootstrap, interval, six_kappas

P1, P2, P3, O12, O13, O23 = PAIRS
DIFFERENCES = [
    ('participant--O1 minus participant--O2', lambda k: k[P1] - k[P2]),
    ('participant--O1 minus participant--O3', lambda k: k[P1] - k[P3]),
    ('participant--O3 minus participant--O2', lambda k: k[P3] - k[P2]),
    ('O1: mean with the other observers minus with the participants', lambda k: (k[O12] + k[O13]) / 2 - k[P1]),
    ('O2: mean with the other observers minus with the participants', lambda k: (k[O12] + k[O23]) / 2 - k[P2]),
    ('O3: mean with the other observers minus with the participants', lambda k: (k[O13] + k[O23]) / 2 - k[P3])]

events = load_events()
kappas, resamples = six_kappas(events), bootstrap(events)
lines = ['Differences between kappas', 'difference | value (98.3% interval) | interval']
for label, difference in DIFFERENCES:
    low, high = interval([difference(r) for r in resamples], 98.3)
    verdict = 'entirely above 0' if low > 0 else 'entirely below 0' if high < 0 else 'includes 0'
    lines.append(f'{label} | {difference(kappas):.2f} ({low:.2f} to {high:.2f}) | {verdict}')
save(lines, 'kappa_differences.txt')
