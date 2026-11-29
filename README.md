SUPSI 2026-27  
Data Visualization course, C-D3202E  
Teacher Giovanni Profeta


# Smart Shortcut or Burnout Route?
Authors: [Eren Arisoy](https://github.com/)

[Smart Shortcut or Burnout Route?](https://dataviz-supsi.github.io/dataviz-template/)


## Abstract
Generative AI has become part of everyday studying. Using a dataset of 50,000 student records, this project shows how weekly hours of AI use relate to burnout risk and skill retention, and how the way students use AI changes the outcome. Burnout risk rises with every extra hour, from 9% at high risk among light users to 90% among the heaviest users. Skill retention stays stable up to about 20 hours a week and then drops, most sharply for students who mainly use AI to get direct answers. Students with advanced prompt-engineering skills retain more in every use case.


## Introduction
**Communication goal.** We want to help university students understand at what point heavy generative-AI use stops paying off and starts to come with burnout and weaker learning, and that *how* they use AI matters as much as *how much*.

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
3. How does perceived AI dependency grow with weekly hours?

*Detail visualization*
1. Which ways of using AI keep skill retention high at heavy usage, and which collapse?
2. Does prompt-engineering skill change skill retention within each use case?
3. Is the institution's AI policy linked to exam anxiety and burnout?


## Data sources
The main source is the AI Student Impact dataset (Kaggle, *link to be added*): 50,000 rows and 16 columns covering study field, year, GPA before and after the semester, weekly AI hours, main use case, prompt-engineering skill, number of tools, paid subscription, traditional study hours, perceived AI dependency, institutional AI policy, exam anxiety, skill retention and burnout risk. There are no missing values and no duplicates.

The dataset does not document how it was collected and some relationships are unusually clean, so it may be simulated. Results are presented as illustrative associations, not causal effects.

[Main datasource](#) *(Kaggle link to be added)*


## Data pre-processing
Weekly AI hours were grouped into seven bands (0–2, 2–5, 5–10, 10–15, 15–20, 20–30, 30–40) and, for the line chart, into 2-hour steps. Shares and averages were computed per group with pandas, and every group was checked to contain at least 200 students. 448 students report exactly 40 hours, which looks like a cap.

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
The page has one overview visualization (two views, switched with buttons) and two detail visualizations.

### 1. Burnout risk by weekly AI hours (overview)
100% stacked columns. The share of students at high burnout risk grows from 9% (0–2 h) to 34% (10–15 h) and 90% (30–40 h).

[<img src="assets/images/viz_01.png" width="800" alt="Burnout risk by weekly AI hours">](assets/dataviz/viz_01.svg)

### 2. Skill retention by weekly AI hours (overview, second view)
Line with interquartile band. Retention stays between 75 and 77 up to about 22 hours a week, then falls to around 65–67.

[<img src="assets/images/viz_02.png" width="800" alt="Skill retention by weekly AI hours">](assets/dataviz/viz_02.svg)

### 3. Skill retention by use case and weekly AI hours (detail)
Heatmap. At 30–40 hours, debugging users still score 70 while direct-answer users fall to 46.

[<img src="assets/images/viz_03.png" width="800" alt="Skill retention by use case and hours">](assets/dataviz/viz_03.svg)

### 4. Skill retention by use case and prompt skill (detail)
Dumbbell chart. Advanced users retain 8–9 points more than beginners; for debugging the gap is 17.5 points.

[<img src="assets/images/viz_04.png" width="800" alt="Skill retention by use case and prompt skill">](assets/dataviz/viz_04.svg)

### Low-fidelity sketches
[<img src="assets/images/sketches/sketch_01_overview.png" width="400" alt="Sketch 1">]()
[<img src="assets/images/sketches/sketch_02_detail.png" width="400" alt="Sketch 2">]()


## Key findings
- Burnout risk rises steadily with weekly AI hours; there is no safe plateau.
- Skill retention is stable up to about 20 hours a week and drops beyond it.
- Below 15 hours the use case hardly matters; above it, getting direct answers is by far the weakest habit.
- Prompt-engineering skill and using more tools go together with higher retention.
