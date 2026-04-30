# From Capital Battle to Multi-Regional War: Spatial Diffusion and Civilian Targeting in Sudan, 2022–2025

## Overview

This POLI3148 data science project uses ACLED event data to examine Sudan's war before and after 15 April 2023. It asks how the outbreak of war changed the geography and civilian impact of political violence, with attention to Khartoum, Darfur, Kordofan, and the Central Nile Corridor. The project produces reproducible Python notebooks, generated summary tables, interactive Plotly figures, and a standalone interactive HTML analytical report.

## Research Question

How did the April 2023 outbreak of war transform the geography and civilian impact of political violence in Sudan?

## Data Source

- Primary dataset: ACLED Sudan event data.
- Intended export range: 2022-01-01 to 2025-04-30.
- Actual event date range in the raw file: 2022-01-02 to 2025-04-30.
- All cleaned events: 19,648.
- Political violence events: 13,580.
- Post-war political violence events: 12,404.

ACLED records reported political violence, demonstrations, and strategic developments. This project does not describe all ACLED events as violence; the main analysis focuses on the political violence subset. Reported fatalities are ACLED estimates and should not be interpreted as a verified death toll.

Data source attribution: This project uses data from the Armed Conflict Location & Event Data Project (ACLED). Users should follow ACLED's attribution requirements: https://acleddata.com/attributionpolicy

## Methodology

The workflow begins with raw data auditing, data cleaning, and validation of expected ACLED columns. The cleaning notebook constructs period and conflict_phase variables using 2023-04-15 as an analytical breakpoint, not as a causal treatment. The main analytical subset includes events where disorder_type contains political violence.

The project groups admin1 units into five analytical region groups: Khartoum, Darfur, Kordofan, Central Nile Corridor, and Other Sudan. The analysis compares pre-war and post-war rates, conflict phases, regional shares, reported fatality burden, and civilian targeting patterns. Spatial diffusion is measured using active admin1 counts and a project-created diffusion score based on 1 - HHI over monthly admin1 event shares. Civilian targeting is analyzed using ACLED's civilian_targeting field. Report-ready Plotly visualizations are generated from the computed tables.

The analysis is descriptive. It shows changes in recorded political violence patterns before and after the breakpoint, but it does not establish a causal effect of 15 April 2023.

## Key Findings

- Political violence intensity rose sharply after the analytical breakpoint: from 2.513 pre-war political violence events per day to 16.605 post-war political violence events per day.
- Reported fatalities also rose sharply: from 5.278 reported fatalities per day before the war to 58.431 after the war began.
- The war onset was Khartoum-centered: Khartoum accounted for 63.3% of political violence events during the war-onset phase.
- By the second war-year phase, the conflict had re-diffused into a more multi-regional wartime geography: Khartoum accounted for 33.4% of events, Darfur for 28.4%, and the Central Nile Corridor for 25.3%.
- Mean active admin1 count increased from 12.0 during the war onset to 16.917 in the second war year.
- Mean admin1 diffusion score increased from 0.551 during the war onset to 0.788 in the second war year. This does not mean the war was simply more diffuse after April 2023 than before; rather, the onset concentrated political violence in Khartoum, followed by re-diffusion by the second year.
- In the second war year, Darfur recorded 11,573 reported fatalities in political violence events, while the Central Nile Corridor recorded 5,771.
- In the second war year, there were 2,637 civilian-targeted political violence events, equal to 43.9% of political violence events in that phase.
- The most frequent post-war actor pair was Military Forces of Sudan (2019-) | Rapid Support Forces, with 5,498 events. This is descriptive supporting evidence, not a claim about actor strategy.

## Limitations

- ACLED records reported events, not the universe of all events that occurred.
- Reported fatalities are estimates and not a verified death toll.
- Conflict reporting in Sudan may be affected by source availability, communication disruption, and access constraints.
- The pre/post design does not establish causality.
- region_group and diffusion_score are project-created analytical constructs.
- Civilian targeting captures ACLED-coded direct targeting of civilians, not all forms of civilian harm.

## Project Structure

```text
data/raw/                              Preserved raw ACLED CSV
data/processed/                        Cleaned ACLED dataset
code/00_raw_data_audit.py              Raw data audit script
code/01_data_cleaning.ipynb            Data cleaning and variable construction
code/02_exploratory_analysis.ipynb     Exploratory analysis
code/03_main_analysis.ipynb            Main descriptive analysis
code/Z_generate_report.py              HTML report generator
docs/index.html                        Final interactive analytical report
outputs/tables/                        Generated CSV and text outputs
outputs/figures/                       Generated interactive figures
README.md                              Project overview and reproduction guide
note_on_ai_use.md                      Required AI-use note
```

## How to Reproduce

From the project root:

1. Create and activate a virtual environment.

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install requirements.

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Confirm the raw data file is present:

   ```text
   data/raw/acled_sudan_2022_2025.csv
   ```

4. Run the raw data audit.

   ```bash
   python code/00_raw_data_audit.py
   ```

5. Run or review notebooks in order:

   - `code/01_data_cleaning.ipynb`
   - `code/02_exploratory_analysis.ipynb`
   - `code/03_main_analysis.ipynb`

6. Regenerate the HTML report.

   ```bash
   python code/Z_generate_report.py
   ```

7. Open the final report:

   ```text
   docs/index.html
   ```

If Jupyter execution is unavailable, the notebooks contain saved outputs and equivalent notebook-runner logic was used during development. The official reproducibility path remains `requirements.txt` plus the notebooks and scripts listed above.

## Interactive Report

The final interactive analytical report is available at `docs/index.html`. If published through GitHub Pages, the `docs/` directory can be used as the publishing source.

## References

- ACLED Codebook: https://acleddata.com/methodology/acled-codebook
- ACLED Fatalities Methodology: https://acleddata.com/methodology/fatalities
- ACLED Regional Overview: Africa | April 2023: https://acleddata.com/update/regional-overview-africa-april-2023
- ACLED About the Conflict Index: https://acleddata.com/general-guide/about-conflict-index
- ACLED Attribution Policy: https://acleddata.com/attributionpolicy
- GitHub Pages publishing source documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## Author

WU XIZHENG  
UID: 3036674912  
POLI3148: Data Science in Politics and Public Administration  
Spring 2026
