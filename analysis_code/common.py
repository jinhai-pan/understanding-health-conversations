"""Shared by all steps: folders, names, the cue list, and reading the event table."""
import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
DATA, OUTPUTS = ROOT / 'data', ROOT / 'outputs'
EVENT_TABLE = DATA / 'event_table.csv'
OBSERVERS = ['O1', 'O2', 'O3']
LEVELS = [-2, -1, 0, 1, 2]

# code saved by the annotation tool: name used in the paper
CUES = {'speech_clarity': 'Speech clarity', 'speech_accuracy': 'Speech accuracy',
        'speech_self_assess': 'Verbal self-assessment',
        'tone_slow_hesitant': 'Slow or hesitant speech', 'tone_fast_fluent': 'Fast or fluent speech',
        'tone_trailing_off': 'Trailing off', 'tone_pause_silence': 'Pause or silence',
        'face_frown': 'Frowning', 'face_nod': 'Nodding', 'face_polite_smile': 'Polite smile',
        'face_engaged': 'Engaged expression',
        'body_lean_forward': 'Leaning forward', 'body_hand_gesture': 'Hand gesture', 'body_shrug': 'Shoulder shrug'}


def load_events():
    """One dictionary per target event; the four ratings are whole numbers."""
    with open(EVENT_TABLE, encoding='utf-8') as f:
        events = list(csv.DictReader(f))
    for e in events:
        for column in ['self_rating'] + OBSERVERS:
            e[column] = int(e[column])
    return events


def cues_of(event, observer):
    """(cues ticked from the list, texts typed under Other) by one observer at one target event."""
    listed, typed = set(), []
    for part in event[observer + '_cues'].split('|'):
        part = part.strip()
        if part.startswith('other'):
            typed.append(part.partition(':')[2].strip())
        elif part and part != 'Not recorded':
            listed.add(part)
    return listed, typed


def percent(count, total):
    return f'{count} ({100 * count / total:.1f}%)'


def save(lines, filename):
    OUTPUTS.mkdir(exist_ok=True)
    text = '\n'.join(lines) + '\n'
    (OUTPUTS / filename).write_text(text, encoding='utf-8')
    print(text + f'(saved to outputs/{filename})')
