# Analysis Code and Annotation Tools

This repository holds the analysis code and annotation tools for a study of understanding in health education conversations.

In the study, 21 participants each had a conversation with a healthcare professional about antibiotics and antimicrobial resistance. Participants then watched their own recording and rated their understanding from -2 (no understanding) to +2 (clear understanding) at moments they chose. These moments are the target events (268 in all). Three observers (O1, O2 and O3) watched the same recordings, rated how well the participant appeared to understand at each target event, and ticked the cues that had influenced each rating.

## Contents

| Folder | What it contains |
|---|---|
| `annotation_tools` | The two tools used to rate the recordings |
| `analysis_code` | The Python scripts for the kappa coefficients, the box plot and the shared cues |

## Annotation tools

Each tool is one HTML file. Download it, open it in a browser (Google Chrome was used for testing) and choose a video from your computer. The video stays on your computer.

- `participant_tool.html`: the participant moves the slider to give a rating, and the tool records the time in the video.
- `observer_tool.html`: the same slider, with two rounds. In Round 2 the observer also ticks the cues that influenced the rating. Only Round 2 is used in the analysis.

"Download CSV" saves the ratings. The scale is labelled "Comprehension Level" in both tools.

## Analysis code

The scripts need Python 3.13 and two packages:

```
pip install -r requirements.txt
python3 analysis_code/run_all.py
```

| Script | What it calculates |
|---|---|
| `step1_kappa_six_pairs.py` | Linear-weighted Cohen's kappa for the six pairs of raters, with 95% bootstrap intervals |
| `step2_kappa_differences.py` | Differences between the kappas, with 98.3% bootstrap intervals |
| `step3_cue_boxplot.py` | The box plot of the ratings that went with each cue |
| `step4_shared_cues.py` | Cues shared by all three observers when their ratings were identical |

`common.py` and `kappa_tools.py` hold the parts that several scripts use.

The counts and percentages that describe the data (participant characteristics, distribution of the ratings, differences between self-ratings and observer ratings, number of times each cue was ticked) were calculated in Microsoft Excel, so there is no script for them.

## Data

The recordings and the ratings are not in this repository, because the participants' consent did not cover sharing them publicly. The scripts therefore run only with a file in this form, saved as `data/event_table.csv`. It has one row per target event, with the self-rating and the three observers' ratings and cues:

```
participant,event,time_s,self_rating,O1,O2,O3,O1_cues,O2_cues,O3_cues
P0001,1,45.2,1,1,0,2,face_nod,,face_nod|face_engaged
```

The second line is an invented example. The observers' ratings had been matched to the target events before this analysis. The results are written to a folder named `outputs`.
