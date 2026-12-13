SUPSI 2026-27  
Data Visualization course, C-D3202E  
Teacher Giovanni Profeta


# Smart Shortcut or Burnout Route?
Authors: [Eren Arisoy](https://github.com/ErenDeSenYeter)

[Smart Shortcut or Burnout Route?](https://erendesenyeter.github.io/AIs-Impact-On-Students/)


## Abstract
This project explores weekly generative AI use, burnout risk and skill retention across 50,000 synthetic student profiles. The share classified at high burnout risk rises from 8.9% in the 0–2 hour band to 89.8% in the 30–40 hour band. Average retention scores vary across hour bands, use cases and levels of prompting experience.


## Introduction
**Communication goal.** We want to help university students explore how the amount and purpose of generative AI use relate to burnout risk and learning in this simulated dataset.

**Target audience.**
- **Name / role:** Lena, 21, second-year bachelor student.
- **Goals:** pass her exams without burning out, and know whether her AI habits help or hurt her learning.
- **Knowledge of the topic:** uses AI tools several hours a week; knows the public debate but not the data.
- **Data literacy:** medium; reads bar and line charts easily, needs short guidance for heatmaps and scores.
- **Context of use:** laptop or phone, between classes or on the train, a few minutes at a time.
- **Secondary audience:** teachers and study coordinators who set AI policies.

**Research questions (by priority).**

*Overview visualization*
1. How does burnout risk change as weekly AI hours increase?
2. Is there a usage level beyond which skill retention starts to drop?

*Detail visualization*
1. Which ways of using AI keep skill retention high at heavy usage, and which collapse?
2. How does average skill retention vary by prompting experience within each use case?


## Data sources
The main source is [*Impact of Ai on Students*](https://www.kaggle.com/datasets/laveshjadon/ai-impact-on-students) by Lavesh Jadon (Kaggle, version 1, CC0): 50,000 rows and 16 columns covering study field, year, GPA before and after the semester, weekly AI hours, main use case, prompt-engineering skill, number of tools, paid subscription, traditional study hours, perceived AI dependency, institutional AI policy, exam anxiety, skill retention and burnout risk. There are no missing values and no duplicates.

The project CSV is byte-identical to Kaggle’s original file, renamed locally. The data are described as synthetic in the [provenance documentation](https://www.kaggle.com/datasets/laveshjadon/ai-impact-on-students/provenance). The charts illustrate patterns in simulated records. They cannot establish prevalence among university students, safe usage thresholds or causal effects.

### Visual references

To make the charts accessible for our primary persona (Lena, medium data literacy, reading on laptop or phone), our visual design draws on three editorial data visualization references:
1. Editorial scrollytelling and progressive disclosure (The Pudding): Single-column narrative pacing with bold takeaway headers, interactive view toggles (Burnout risk vs. Skill retention), and collapsible Visualization protocol notes so technical metadata does not clutter the reading flow.
2. Benchmark-centered diverging heatmaps (The New York Times — The Upshot): Encoding matrix cells with a two-hue diverging palette centered on the dataset's global mean (75.8 average retention) rather than zero, immediately separating healthy retention (blue) from below-average drop-offs (red).
3. Connected dot plots for group comparisons (Pew Research Center): Using a dumbbell chart instead of grouped bars to compare Beginner and Advanced prompting skill across use cases, encoding the retention gap directly through the length of the connecting segment.


## Data pre-processing
Weekly AI hours were grouped into seven bands (0–2, 2–5, 5–10, 10–15, 15–20, 20–30, 30–40) and, for the line chart, into 2-hour steps. Shares and averages were computed per group with pandas, and every group was checked to contain at least 200 students. 448 synthetic records have exactly 40 hours, the upper limit in the file.

```Python
import pandas as pd

df = pd.read_csv("data/ai_student_impact_dataset.csv")
bins = [-0.1, 2, 5, 10, 15, 20, 30, 40]
labels = ["0–2", "2–5", "5–10", "10–15", "15–20", "20–30", "30–40"]
df["hours_bin"] = pd.cut(df["Weekly_GenAI_Hours"], bins, labels=labels)

burnout = pd.crosstab(df["hours_bin"], df["Burnout_Risk_Level"], normalize="index") * 100
heatmap = df.pivot_table(index="Primary_Use_Case", columns="hours_bin",
                         values="Skill_Retention_Score", aggfunc="mean", observed=True)
```

All charts are generated with `python3 scripts/make_charts.py`; the aggregated tables are saved in `data/processed/`.


## Data visualizations
The page opens with weekly usage, continues with two detail visualizations and ends with an overview that switches between retention and burnout.

### Introduction. Weekly AI use among students
Horizontal bars show each band’s share of all 50,000 records, with exact counts at right. Together, the first three bands account for 69.5% of the dataset.

[<img src="assets/images/viz_05.png" width="800" alt="Weekly AI use among students">](assets/dataviz/viz_05.svg)

[Protocol](assets/dataviz/protocols/05/index.html) · [Dataset and metadata](assets/dataviz/dataset+metadata.zip)

### 1. Skill retention by use case and weekly AI hours (detail)
Heatmap. At 30–40 hours, debugging users still score 70 while direct-answer users fall to 46.

[<img src="assets/images/viz_03.png" width="800" alt="Skill retention by use case and hours">](assets/dataviz/viz_03.svg)

[Protocol](assets/dataviz/protocols/03/index.html) · [Dataset and metadata](assets/dataviz/dataset+metadata.zip)

### 2. Skill retention by use case and prompt skill (detail)
Dumbbell chart. The advanced group averages 8–9 points more than beginners in four use cases. For debugging, the gap is 17.5 points.

[<img src="assets/images/viz_04.png" width="800" alt="Skill retention by use case and prompt skill">](assets/dataviz/viz_04.svg)

[Protocol](assets/dataviz/protocols/04/index.html) · [Dataset and metadata](assets/dataviz/dataset+metadata.zip)

### 3. Skill retention by weekly AI hours (overview, first view)
Line with interquartile band. Retention stays between 75 and 77 up to about 22 hours a week, then falls to around 65–67.

[<img src="assets/images/viz_02.png" width="800" alt="Skill retention by weekly AI hours">](assets/dataviz/viz_02.svg)

[Protocol](assets/dataviz/protocols/02/index.html) · [Dataset and metadata](assets/dataviz/dataset+metadata.zip)

### 4. Burnout risk by weekly AI hours (overview, second view)
100% stacked columns. The share of students at high burnout risk grows from 9% (0–2 h) to 34% (10–15 h) and 90% (30–40 h).

[<img src="assets/images/viz_01.png" width="800" alt="Burnout risk by weekly AI hours">](assets/dataviz/viz_01.svg)

[Protocol](assets/dataviz/protocols/01/index.html) · [Dataset and metadata](assets/dataviz/dataset+metadata.zip)

### Low-fidelity sketches
[<img src="assets/images/sketches/sketch_01_overview.png" width="400" alt="Sketch 1">]()
[<img src="assets/images/sketches/sketch_02_detail.png" width="400" alt="Sketch 2">]()


## Key findings
- The share of simulated profiles at high burnout risk rises across successive hour bands.
- Average retention scores are around 75–77 through the 20–22 hour band and are lower in the heavier-use bands.
- In the 30–40 hour band, getting direct answers has the lowest average retention among the five use cases.
- Prompt-engineering skill and using more tools go together with higher retention.
