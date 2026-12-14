"""Step 3. Ratings that went with each cue: the box plot, and the numbers behind it.

For each of the 14 listed cues the figure has four boxes side by side, from left to right:
    participants' self-ratings at the target events where at least one observer ticked the cue
        (each target event is taken once, however many observers ticked the cue there)
    O1's ratings at the target events where O1 ticked the cue, and the same for O2 and O3
A box runs from the first to the third quartile, the thick line is the median, and the thin line runs from the lowest
to the highest rating. With fewer than five ratings, the single ratings are plotted instead of a box.
"Other" is left out.

Reads   data/event_table.csv
Writes  outputs/fig_cue_ratings_by_observer.pdf and .png, outputs/cue_ratings_quartiles.txt
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from common import OBSERVERS, OUTPUTS as OUT, cues_of, load_events

ROWS = [('(a)', [('Speech content', [('speech_clarity', 'Speech clarity'), ('speech_accuracy', 'Speech accuracy'),
                                     ('speech_self_assess', 'Verbal\nself-assessment')]),
                 ('Tone, rhythm and pace', [('tone_slow_hesitant', 'Slow or hesitant\nspeech'), ('tone_fast_fluent', 'Fast or fluent\nspeech'),
                                            ('tone_trailing_off', 'Trailing off'), ('tone_pause_silence', 'Pause or silence')])]),
        ('(b)', [('Facial expression', [('face_frown', 'Frowning'), ('face_nod', 'Nodding'), ('face_polite_smile', 'Polite smile'),
                                        ('face_engaged', 'Engaged\nexpression')]),
                 ('Body language and gesture', [('body_lean_forward', 'Leaning forward'), ('body_hand_gesture', 'Hand gesture'),
                                                ('body_shrug', 'Shoulder shrug')])])]
MIN_FOR_BOX = 5
WHISKERS = True       # False: leave out the thin line from the lowest to the highest rating of each box
# the four boxes of a cue, left to right: name in the legend, edge, fill, median line, marker for single ratings
RATERS = [('self', "Participants' self-ratings", '#52514e', 'white', '#0b0b0b', 's'),
          ('O1', "O1's ratings", '#2a78d6', '#c9ddf5', '#174f96', 'o'),
          ('O2', "O2's ratings", '#eb6834', '#f9d3c4', '#a8431c', 'o'),
          ('O3', "O3's ratings", '#1baf7a', '#c3ead9', '#0f6b4b', 'o')]
INK, SECOND, GRID, RULE = '#0b0b0b', '#52514e', '#e1e0d9', '#c9c8c1'
HALF = 0.075                              # half the width of a box
PLACE = [-0.285, -0.095, 0.095, 0.285]    # where the four boxes stand around the middle of their cue

OUT.mkdir(exist_ok=True)
events = load_events()
def ticked(event, observer, code):
    return code in cues_of(event, observer)[0]

def ratings(rater, code):
    """The ratings of one box."""
    if rater == 'self':      # every target event where at least one observer ticked the cue, once
        return [int(e['self_rating']) for e in events if any(ticked(e, o, code) for o in OBSERVERS)]
    return [int(e[rater]) for e in events if ticked(e, rater, code)]

# ---- numbers behind the figure
lines = ['cue | box | ratings | Q1 / median / Q3 | lowest to highest']
for _, groups in ROWS:
    for _, cues in groups:
        for code, label in cues:
            for rater, name, *_ in RATERS:
                v = ratings(rater, code)
                q = ' / '.join(f'{x:g}' for x in np.percentile(v, [25, 50, 75]))
                note = f'   (fewer than {MIN_FOR_BOX}: single ratings plotted, {sorted(v)})' if len(v) < MIN_FOR_BOX else ''
                lines.append(f"{label.replace(chr(10), ' ')} | {name} | {len(v)} | {q} | {min(v):g} to {max(v):g}{note}")
(OUT / 'cue_ratings_quartiles.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')

# ---- figure
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
                     'font.size': 7.5, 'axes.linewidth': 0.6, 'pdf.fonttype': 42})

def draw(ax, x, values, edge, fill, median_colour, marker):
    v = np.array(values, dtype=float)
    if len(v) < MIN_FOR_BOX:                         # single ratings, spread sideways so that equal ones show
        offsets = np.linspace(-0.045, 0.045, len(v)) if len(v) > 1 else [0]
        ax.scatter(x + np.array(offsets), np.sort(v), s=10, marker=marker, zorder=4, linewidths=0.8,
                   facecolors=fill if fill == 'white' else edge, edgecolors=edge)
        return
    q1, median, q3 = np.percentile(v, [25, 50, 75])
    if WHISKERS:
        ax.plot([x, x], [v.min(), v.max()], color=edge, lw=0.6, zorder=2, solid_capstyle='butt')
    ax.add_patch(plt.Rectangle((x - HALF, q1), 2 * HALF, q3 - q1, zorder=3, lw=0.8, edgecolor=edge, facecolor=fill))
    ax.plot([x - HALF, x + HALF], [median, median], color=median_colour, lw=1.9, zorder=5, solid_capstyle='butt')

fig, axes = plt.subplots(2, 1, figsize=(7.48, 4.75))
for ax, (tag, groups) in zip(axes, ROWS):
    cues = [cue for _, group_cues in groups for cue in group_cues]
    for level in (-2, -1, 0, 1, 2):
        ax.axhline(level, color=GRID, lw=0.5, zorder=1)
    start = 0
    for i, (group, group_cues) in enumerate(groups):
        if i:
            ax.axvline(start - 0.5, color=RULE, lw=0.5, zorder=1)
        ax.text(start + (len(group_cues) - 1) / 2, 1.03, group, transform=ax.get_xaxis_transform(),
                ha='center', va='bottom', fontsize=7.5, color=SECOND)
        start += len(group_cues)
    for i, (code, label) in enumerate(cues):
        for place, (rater, name, edge, fill, median_colour, marker) in zip(PLACE, RATERS):
            draw(ax, i + place, ratings(rater, code), edge, fill, median_colour, marker)
    ax.set_ylim(-2.3, 2.3)
    ax.set_yticks([-2, -1, 0, 1, 2]); ax.set_yticklabels(['−2', '−1', '0', '+1', '+2'])
    ax.set_ylabel('Rating')
    ax.set_xlim(-0.5, len(cues) - 0.5)
    ax.set_xticks(range(len(cues)))
    ax.set_xticklabels([label for _, label in cues])
    ax.tick_params(length=2.5, width=0.6)
    ax.tick_params(axis='x', length=0, pad=4)
    ax.text(-0.062, 1.03, tag, transform=ax.transAxes, ha='left', va='bottom', fontsize=9, fontweight='bold', color=INK)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
handles = [Patch(facecolor=fill, edgecolor=edge, linewidth=0.8, label=name) for _, name, edge, fill, _, _ in RATERS]
handles.append(Line2D([0], [0], color=INK, lw=1.9, label='Median'))
if WHISKERS:
    handles.append(Line2D([0], [0], color=SECOND, lw=0.6, label='Lowest to highest rating'))
fig.legend(handles=handles, loc='upper center', ncol=len(handles), frameon=False, fontsize=7.5,
           bbox_to_anchor=(0.53, 1.0), handlelength=1.6, columnspacing=1.6, borderaxespad=0.2)
fig.subplots_adjust(left=0.07, right=0.995, top=0.895, bottom=0.085, hspace=0.42)
fig.savefig(OUT / 'fig_cue_ratings_by_observer.pdf')
fig.savefig(OUT / 'fig_cue_ratings_by_observer.png', dpi=200)
print('\n'.join(lines))
print('(saved to outputs: cue_ratings_quartiles.txt, fig_cue_ratings_by_observer.pdf, fig_cue_ratings_by_observer.png)')
