"""Step 4. Cues shared by the observers at the target events where their ratings were identical.

Part A: all four ratings identical (the self-rating and the three observers' ratings).
Part B: the three observers' ratings identical, the self-rating different.
A cue is shared when all three observers ticked it at the same target event. Texts typed under Other count as shared
when all three observers typed the same text there (capital letters ignored).

Reads   data/event_table.csv
Writes  outputs/shared_cues.txt
"""
import collections
from common import CUES, LEVELS, OBSERVERS, cues_of, load_events, percent, save

events = load_events()
agreed = [e for e in events if e['O1'] == e['O2'] == e['O3']]
parts = {'Part A (all four ratings identical)': [e for e in agreed if e['self_rating'] == e['O1']],
         "Part B (observers' ratings identical, self-rating different)": [e for e in agreed if e['self_rating'] != e['O1']]}


def shared(event):
    """(cues from the list, typed texts) given by all three observers at this target event."""
    listed, typed = zip(*(cues_of(event, o) for o in OBSERVERS))
    words = [{w.strip().lower() for text in t for w in text.split(',') if w.strip()} for t in typed]
    return set.intersection(*listed), set.intersection(*words)


def with_shared_cue(chosen):
    return percent(sum(bool(shared(e)[0]) for e in chosen), len(chosen)) if chosen else '0'


lines = [f'Observers gave identical ratings at {len(agreed)} of {len(events)} target events; '
         f'a cue from the list was shared at {with_shared_cue(agreed)}']
for title, chosen in parts.items():
    lines += ['', f'{title}: {len(chosen)} target events, a cue shared at {with_shared_cue(chosen)}']
    for level in reversed(LEVELS):
        here = [e for e in chosen if e['O1'] == level]
        ticks = collections.Counter(c for e in here for o in OBSERVERS for c in cues_of(e, o)[0])
        other = sum(bool(cues_of(e, o)[1]) for e in here for o in OBSERVERS)
        together = collections.Counter(c for e in here for c in shared(e)[0])
        typed = collections.Counter(w for e in here for w in shared(e)[1])
        if not here:
            lines.append(f'   Rating {level:+d}: no target event' if level else '   Rating 0: no target event')
            continue
        lines += [(f'   Rating {level:+d}' if level else '   Rating 0') + f': target events {len(here)}',
                  '      times each cue was ticked: ' + (', '.join(f'{CUES[c].lower()} {ticks[c]}' for c in CUES if ticks[c]) or 'none')
                  + (f', other {other}' if other else ''),
                  '      shared by all three observers: '
                  + ('; '.join([f'{CUES[c].lower()} ({k})' for c, k in together.most_common()]
                               + [f'"{w}", typed under Other ({k})' for w, k in typed.most_common()]) or 'none')]
for label, levels in [('positive (+1 or +2)', (1, 2)), ('0', (0,)), ('negative (-1 or -2)', (-1, -2))]:
    here = [e for e in agreed if e['O1'] in levels]
    lines += ([''] if levels == (1, 2) else []) + [f'Identical rating {label}: {len(here)} target events, a cue shared at {with_shared_cue(here)}']
save(lines, 'shared_cues.txt')
