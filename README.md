# Which Nigerian states are leaving children unprotected?

An analysis of vaccination, malaria and child deaths in all 36 states and the FCT, using national survey data from 2013 to 2025.
Tools: Python (pandas), SQL (SQLite), Power BI.

## Main findings

1. **Three states stand far apart.** In 2024, more than 8 in 10 children in Sokoto (86.5%), Kebbi (84.0%) and Zamfara (82.6%) had not received a first DPT vaccine. The national figure was 37.1%.
2. **Four states are in the worst ten on all three measures** (zero-dose, malaria and under-five deaths): Kebbi, Zamfara, Kano and Yobe.
3. **The problem in the North West is reaching children at all.** 53.9% there never got a first dose, and only 6.4 points more were lost between the first and third dose. In the South East, few children miss the first dose (6.9%), but 13.8 points are lost before the third.
4. **Progress is uneven.** From 2018 to 2024, zero-dose fell by 28.7 points in Gombe and 17.7 in Katsina, but rose by 37.1 points in Kogi.

![Ten worst states](charts/1_worst_states.png)
![Kebbi and Nigeria](charts/2_kebbi_vs_nigeria.png)

## The measure that looked right but was not

The survey also publishes "received no vaccinations". For Kebbi it goes from 5.8% in 2013 to 78.1% in 2024, which looks like a collapse in vaccination.

It is misleading. In 2013, 92.8% of Kebbi children had received polio drops, but only 4.9% had a first DPT dose. One polio dose is enough to take a child out of "no vaccinations". By 2024 polio coverage was 16.9%, so the measure jumped, while DPT 1 went from 4.9% to 16.0%.

This analysis therefore uses **zero-dose: children without a first DPT vaccine**, a common sign that routine health services are not reaching a child.

![Polio and DPT in Kebbi](charts/3_why_zero_dose.png)

## What a health programme could do with this

- Put first-contact outreach in Sokoto, Kebbi and Zamfara ahead of reminder systems, because most children there never start.
- Use follow-up and reminders in the South East, where children start but do not finish.
- Find out what happened in Kogi before planning there. The survey shows the rise but not the reason.

## Limits

- These are survey estimates. For vaccination in 2024, state samples ranged from 49 to 271 children, with 12 states under 100, and the source gives no margin of error. Small changes may be chance.
- **2025 state figures use small samples** (Kebbi: 65 children), so state rankings use 2024. The `small_sample` column marks anything under 100.
- The latest state malaria figures are from 2021. Malaria testing covers ages 6-59 months and was done in different seasons.
- Under-five deaths cover the ten years before each survey, not a single year.
- The data shows where problems are, not what causes them.

## Run it

```
pip install -r requirements.txt
python fetch.py        # download from the DHS Program API
python build.py        # clean CSVs + SQLite database
python test_build.py   # check every value against the source
python run_sql.py      # answers from sql/queries.sql
python charts.py
```

Data model: `fact_health` joined to `dim_area`, `dim_survey` and `dim_indicator`. Files for Power BI are in `data/clean/`.



## Dashboard

Open `nigeria-child-health.pbix` in Power BI Desktop and choose a state.

![Power BI dashboard](charts/dashboard.jpg)

Source: The DHS Program Indicator Data API, The Demographic and Health Surveys Program, ICF. https://api.dhsprogram.com

Built with help from an AI coding assistant.
