"""Generate the final interactive HTML analytical report.

The report is generated from Phase 3 CSV outputs. It regenerates Plotly figures
inside this script and embeds them directly into docs/index.html, with Plotly.js
included inline once.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
VENDOR_PATH = PROJECT_ROOT / ".tmp" / "vendor"

try:
    import plotly.express as px
    import plotly.graph_objects as go
    import plotly.io as pio
    from plotly.subplots import make_subplots
except ImportError:
    if VENDOR_PATH.exists():
        sys.path.insert(0, str(VENDOR_PATH))
        import plotly.express as px
        import plotly.graph_objects as go
        import plotly.io as pio
        from plotly.subplots import make_subplots
    else:
        raise ImportError(
            "Plotly is required. Install requirements.txt, or provide the temporary "
            ".tmp/vendor fallback used in earlier phases."
        )


TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
DOCS_DIR = PROJECT_ROOT / "docs"
OUTPUT_PATH = DOCS_DIR / "index.html"

BREAKPOINT = pd.Timestamp("2023-04-15")
PHASE_ORDER = ["pre_war_baseline", "war_onset", "war_year_1", "war_year_2"]
REGION_ORDER = ["Khartoum", "Darfur", "Kordofan", "Central Nile Corridor", "Other Sudan"]

REFERENCES = [
    {
        "label": "ACLED. ACLED Codebook.",
        "url": "https://acleddata.com/methodology/acled-codebook",
    },
    {
        "label": "ACLED. Fatalities Methodology.",
        "url": "https://acleddata.com/methodology/fatalities",
    },
    {
        "label": "ACLED. Regional Overview: Africa | April 2023.",
        "url": "https://acleddata.com/update/regional-overview-africa-april-2023",
    },
    {
        "label": "ACLED. About the Conflict Index.",
        "url": "https://acleddata.com/general-guide/about-conflict-index",
    },
]


REQUIRED_TABLES = {
    "pre_post": "main_pre_post_rate_comparison.csv",
    "phase_rates": "main_conflict_phase_rate_summary.csv",
    "monthly_trends": "main_monthly_political_violence_trends.csv",
    "monthly_regions": "main_monthly_region_group_shares.csv",
    "diffusion_month": "main_spatial_diffusion_by_month.csv",
    "diffusion_phase": "main_spatial_diffusion_by_phase.csv",
    "region_phase": "main_region_phase_burden.csv",
    "civilian": "main_civilian_targeting_analysis.csv",
    "event_shift": "main_event_type_shift_political_violence.csv",
    "actor_phase": "main_top_actor_pairs_by_phase.csv",
    "actor_postwar": "main_top_actor_pairs_postwar.csv",
    "findings": "main_findings_for_report.csv",
}


def read_table(filename: str, parse_dates: list[str] | None = None) -> pd.DataFrame:
    path = TABLE_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Required table is missing: outputs/tables/{filename}")
    return pd.read_csv(path, parse_dates=parse_dates)


def pct(value: float, digits: int = 1) -> str:
    return f"{float(value) * 100:.{digits}f}%"


def num(value: float, digits: int = 3) -> str:
    return f"{float(value):.{digits}f}"


def whole(value: float) -> str:
    return f"{float(value):,.0f}"


def finding(findings: pd.DataFrame, key: str):
    row = findings.loc[findings["finding_key"] == key]
    if row.empty:
        raise KeyError(f"Missing finding key: {key}")
    value = row["finding_value"].iloc[0]
    try:
        return float(value)
    except (TypeError, ValueError):
        return str(value)


def phase_value(table: pd.DataFrame, phase: str, column: str) -> float:
    row = table.loc[table["conflict_phase"] == phase]
    if row.empty:
        raise KeyError(f"Missing phase {phase} in table")
    return float(row[column].iloc[0])


def add_breakpoint_reference(fig):
    x_value = BREAKPOINT.strftime("%Y-%m-%d")
    fig.add_shape(
        type="line",
        xref="x",
        yref="paper",
        x0=x_value,
        x1=x_value,
        y0=0,
        y1=1,
        line={"color": "#111827", "dash": "dash", "width": 1},
    )
    fig.add_annotation(
        x=x_value,
        y=1,
        xref="x",
        yref="paper",
        text="15 Apr 2023",
        showarrow=False,
        xanchor="left",
        yanchor="bottom",
        font={"size": 11, "color": "#111827"},
    )
    return fig


def standard_layout(fig, height: int = 520):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin={"l": 60, "r": 50, "t": 70, "b": 60},
        font={"family": "Arial, sans-serif", "size": 13, "color": "#1f2937"},
        title_font={"size": 18, "color": "#111827"},
        legend_title_font={"size": 12},
    )
    return fig


def figure_divs(tables: dict[str, pd.DataFrame]) -> list[str]:
    monthly = tables["monthly_trends"].copy()
    monthly_regions = tables["monthly_regions"].copy()
    diffusion_month = tables["diffusion_month"].copy()
    region_phase = tables["region_phase"].copy()
    civilian = tables["civilian"].copy()
    event_shift = tables["event_shift"].copy()

    for table in [monthly, monthly_regions, diffusion_month]:
        table["month_start"] = pd.to_datetime(table["month_start"])

    fig_01 = go.Figure()
    fig_01.add_bar(
        x=monthly["month_start"],
        y=monthly["political_violence_event_count"],
        name="Political violence events",
        marker_color="#2563eb",
        opacity=0.78,
    )
    fig_01.add_trace(
        go.Scatter(
            x=monthly["month_start"],
            y=monthly["reported_fatalities"],
            name="Reported fatalities",
            yaxis="y2",
            mode="lines+markers",
            line={"color": "#b91c1c", "width": 2.4},
        )
    )
    add_breakpoint_reference(fig_01)
    fig_01.update_layout(
        title="Monthly Political Violence Events and Reported Fatalities",
        xaxis_title="Month",
        yaxis={"title": "Political violence event count"},
        yaxis2={"title": "Reported fatalities", "overlaying": "y", "side": "right"},
        hovermode="x unified",
        legend_title_text="Series",
        bargap=0.08,
    )
    standard_layout(fig_01)

    fig_02 = px.area(
        monthly_regions,
        x="month_start",
        y="share_of_monthly_political_violence_events",
        color="region_group",
        category_orders={"region_group": REGION_ORDER},
        title="Regional Share of Political Violence Events Over Time",
        labels={
            "month_start": "Month",
            "share_of_monthly_political_violence_events": "Share of monthly political violence events",
            "region_group": "Region group",
        },
    )
    add_breakpoint_reference(fig_02)
    fig_02.update_yaxes(tickformat=".0%", range=[0, 1])
    fig_02.update_layout(hovermode="x unified", legend_title_text="Region group")
    standard_layout(fig_02)

    fig_03 = go.Figure()
    fig_03.add_bar(
        x=diffusion_month["month_start"],
        y=diffusion_month["active_admin1_count"],
        name="Active admin1 count",
        marker_color="#047857",
        opacity=0.72,
    )
    fig_03.add_trace(
        go.Scatter(
            x=diffusion_month["month_start"],
            y=diffusion_month["admin1_diffusion_score"],
            name="Admin1 diffusion score (1 - HHI)",
            yaxis="y2",
            mode="lines+markers",
            line={"color": "#7c3aed", "width": 2.4},
            hovertemplate="Higher score means less concentration<br>%{x|%Y-%m}: %{y:.3f}<extra></extra>",
        )
    )
    add_breakpoint_reference(fig_03)
    fig_03.update_layout(
        title="Monthly Spatial Diffusion Indicators",
        xaxis_title="Month",
        yaxis={"title": "Active admin1 count"},
        yaxis2={"title": "Admin1 diffusion score (1 - HHI)", "overlaying": "y", "side": "right", "range": [0, 1]},
        hovermode="x unified",
        legend_title_text="Indicator",
    )
    standard_layout(fig_03)

    burden_long = pd.concat(
        [
            region_phase.assign(
                metric="Political violence event share",
                share=region_phase["share_of_phase_political_violence_events"],
            ),
            region_phase.assign(
                metric="Reported fatality share",
                share=region_phase["share_of_phase_reported_fatalities"],
            ),
        ],
        ignore_index=True,
    )
    fig_04 = px.bar(
        burden_long,
        x="conflict_phase",
        y="share",
        color="region_group",
        facet_col="metric",
        barmode="stack",
        category_orders={"conflict_phase": PHASE_ORDER, "region_group": REGION_ORDER},
        title="Regional Shares by Conflict Phase",
        labels={
            "conflict_phase": "Conflict phase",
            "share": "Share within conflict phase",
            "region_group": "Region group",
        },
    )
    fig_04.update_yaxes(tickformat=".0%", range=[0, 1])
    fig_04.update_layout(legend_title_text="Region group")
    standard_layout(fig_04, height=560)

    plot_ct = civilian.loc[civilian["grouping_level"] == "region_group_x_conflict_phase"].copy()
    fig_05 = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=(
            "Civilian-targeted event count",
            "Civilian-targeted share",
        ),
    )
    phase_colors = {
        "pre_war_baseline": "#4c78a8",
        "war_onset": "#f58518",
        "war_year_1": "#54a24b",
        "war_year_2": "#b279a2",
    }
    for phase in PHASE_ORDER:
        phase_data = plot_ct.loc[plot_ct["conflict_phase"] == phase]
        phase_data = phase_data.set_index("region_group").reindex(REGION_ORDER).reset_index()
        fig_05.add_trace(
            go.Bar(
                x=phase_data["region_group"],
                y=phase_data["civilian_targeted_event_count"],
                name=phase,
                legendgroup=phase,
                marker_color=phase_colors[phase],
            ),
            row=1,
            col=1,
        )
        fig_05.add_trace(
            go.Bar(
                x=phase_data["region_group"],
                y=phase_data["civilian_targeted_share"],
                name=phase,
                legendgroup=phase,
                marker_color=phase_colors[phase],
                showlegend=False,
            ),
            row=1,
            col=2,
        )
    fig_05.update_layout(
        title="Civilian Targeting Counts and Shares by Region and Phase",
        barmode="group",
        legend_title_text="Conflict phase",
    )
    fig_05.update_yaxes(title_text="Event count", row=1, col=1)
    fig_05.update_yaxes(title_text="Share of political violence events", tickformat=".0%", range=[0, 1], row=1, col=2)
    fig_05.update_xaxes(tickangle=-20)
    standard_layout(fig_05, height=560)

    fig_06_data = event_shift.loc[event_shift["grouping_level"] == "conflict_phase"].copy()
    fig_06 = px.bar(
        fig_06_data,
        x="time_group",
        y="event_share",
        color="political_violence_event_category",
        barmode="stack",
        category_orders={"time_group": PHASE_ORDER},
        title="Event Type Shares Within Political Violence",
        labels={
            "time_group": "Conflict phase",
            "event_share": "Share of political violence events",
            "political_violence_event_category": "Event category",
        },
    )
    fig_06.update_yaxes(tickformat=".0%", range=[0, 1])
    fig_06.update_layout(legend_title_text="Event category")
    standard_layout(fig_06, height=520)

    figures = [fig_01, fig_02, fig_03, fig_04, fig_05, fig_06]
    divs = []
    for index, fig in enumerate(figures):
        divs.append(
            pio.to_html(
                fig,
                full_html=False,
                include_plotlyjs=True if index == 0 else False,
                config={"responsive": True, "displaylogo": False},
            )
        )
    return divs


def section(title: str, body: str) -> str:
    return f"<section><h2>{html.escape(title)}</h2>{body}</section>"


def para(text: str) -> str:
    return f"<p>{text}</p>"


def figure_block(div: str, caption: str, figure_id: str) -> str:
    return (
        f'<figure id="{figure_id}">'
        f"{div}"
        f'<figcaption>{caption}</figcaption>'
        "</figure>"
    )


def count_words(text_blocks: list[str]) -> int:
    text = " ".join(re.sub(r"<[^>]+>", " ", block) for block in text_blocks)
    return len(re.findall(r"\b[\w'-]+\b", text))


def build_report(tables: dict[str, pd.DataFrame], fig_divs: list[str]) -> tuple[str, int, list[str]]:
    findings = tables["findings"]
    phase_rates = tables["phase_rates"]
    diffusion_phase = tables["diffusion_phase"]

    pre_events_day = finding(findings, "pre_war_events_per_day")
    post_events_day = finding(findings, "post_war_events_per_day")
    pre_fat_day = finding(findings, "pre_war_reported_fatalities_per_day")
    post_fat_day = finding(findings, "post_war_reported_fatalities_per_day")
    onset_khartoum = finding(findings, "war_onset_khartoum_event_share")
    y2_khartoum = finding(findings, "war_year_2_khartoum_event_share")
    y2_darfur = finding(findings, "war_year_2_darfur_event_share")
    y2_central = finding(findings, "war_year_2_central_nile_corridor_event_share")
    onset_admin1 = finding(findings, "war_onset_active_admin1_mean")
    y2_admin1 = finding(findings, "war_year_2_active_admin1_mean")
    onset_diff = finding(findings, "war_onset_admin1_diffusion_score_mean")
    y2_diff = finding(findings, "war_year_2_admin1_diffusion_score_mean")
    y2_darfur_fat = finding(findings, "war_year_2_darfur_reported_fatalities")
    y2_central_fat = finding(findings, "war_year_2_central_nile_reported_fatalities")
    y2_civ_count = finding(findings, "war_year_2_civilian_targeted_event_count")
    y2_civ_share = finding(findings, "war_year_2_civilian_targeted_share")
    top_pair = finding(findings, "top_postwar_actor_pair")
    top_pair_count = finding(findings, "top_postwar_actor_pair_event_count")

    pre_civ_share = phase_value(phase_rates, "pre_war_baseline", "civilian_targeted_share")
    onset_civ_share = phase_value(phase_rates, "war_onset", "civilian_targeted_share")
    y1_civ_share = phase_value(phase_rates, "war_year_1", "civilian_targeted_share")
    pre_diff = phase_value(diffusion_phase, "pre_war_baseline", "mean_admin1_diffusion_score")
    y1_diff = phase_value(diffusion_phase, "war_year_1", "mean_admin1_diffusion_score")

    narrative_blocks: list[str] = []

    abstract = (
        "This report uses ACLED Sudan event data from 2022-01-02 to 2025-04-30 to examine how "
        "the April 2023 outbreak of war reshaped political violence, reported fatalities, spatial "
        "concentration, and civilian targeting. The analysis is descriptive and focuses mainly on "
        "13,580 ACLED political violence events, using 2023-04-15 as an analytical breakpoint rather "
        "than a causal treatment. Political violence event rates rose from "
        f"{num(pre_events_day)} to {num(post_events_day)} events per day after the breakpoint, while "
        f"reported fatalities rose from {num(pre_fat_day)} to {num(post_fat_day)} per day. The war "
        "onset was strongly Khartoum-centered, but by the second year the wartime geography had become "
        "more multi-regional, with Darfur and the Central Nile Corridor accounting for much larger shares "
        "of events and reported fatalities. Civilian-targeted political violence increased in absolute "
        "count, but its share varied across phases."
    )
    narrative_blocks.append(abstract)

    intro = (
        "Fighting between the Sudanese Armed Forces (SAF) and the Rapid Support Forces (RSF) began on "
        "15 April 2023 and quickly altered the scale and geography of recorded conflict activity in Sudan. "
        "ACLED's April 2023 regional overview described SAF-RSF battles as a major component of Sudan's "
        "political violence after 15 April and highlighted the centrality of Khartoum in the early fighting. "
        "This project asks: how did the April 2023 outbreak of war transform the geography and civilian "
        "impact of political violence in Sudan? The answer matters because event counts, reported fatality "
        "burden, and civilian targeting describe different dimensions of conflict. A region can account for "
        "many events without bearing the largest reported fatality burden, and a phase can have a high civilian "
        "targeting share while still having fewer civilian-targeted events in absolute terms."
    )
    narrative_blocks.append(intro)

    methodology = (
        "The primary data source is an ACLED Sudan export with an intended range of 2022-01-01 to "
        "2025-04-30; the actual event-date range in the file is 2022-01-02 to 2025-04-30. The dataset "
        "contains 19,648 ACLED events, of which 13,580 are classified here as political violence because "
        "their disorder type contains political violence. The post-war political violence subset contains "
        "12,404 events. Key variables include event_date, disorder_type, event_type, region_group, admin1, "
        "civilian_targeting, and fatalities. Derived variables include period, conflict_phase, region_group, "
        "is_political_violence, civilian_targeted, and a monthly spatial diffusion score. Region_group is a "
        "project classification grouping admin1 units into Khartoum, Darfur, Kordofan, the Central Nile Corridor, "
        "and Other Sudan. The diffusion score is 1 minus the Herfindahl-Hirschman Index over monthly admin1 event "
        "shares, so higher values indicate less concentration across admin1 units. The design is descriptive: it "
        "compares periods and phases without claiming that the breakpoint alone caused the observed changes. The "
        "period variable separates events before and after 15 April 2023, while conflict_phase separates the data "
        "into a pre-war baseline, war onset, war year 1, and war year 2. This makes the analysis sensitive to timing "
        "inside the post-war period rather than treating all post-15 April events as one uniform block."
    )
    narrative_blocks.append(methodology)

    finding1 = (
        "The first result is a sharp increase in political violence intensity and reported fatalities after "
        "15 April 2023. In the pre-war period, ACLED records an average of "
        f"{num(pre_events_day)} political violence events per day. After the breakpoint, that rate rises to "
        f"{num(post_events_day)} per day. The reported fatality rate changes even more sharply, from "
        f"{num(pre_fat_day)} reported fatalities per day before the war to {num(post_fat_day)} after it. "
        "These are rate comparisons, not raw-total comparisons, because the pre-war and post-war windows have "
        "different lengths. Figure 1 shows that both monthly political violence counts and reported fatalities "
        "move to a different scale after the war begins, while still fluctuating month to month. The finding should "
        "therefore be read as a change in recorded intensity and reported fatality burden, not as a complete measure "
        "of all harm experienced during the war."
    )
    narrative_blocks.append(finding1)

    finding2a = (
        "The second result concerns geography. The war onset was not simply a broad national diffusion from the "
        "start; it was highly concentrated. During the war-onset phase, Khartoum accounts for "
        f"{pct(onset_khartoum)} of political violence events. By the second war-year phase, Khartoum's event share falls to "
        f"{pct(y2_khartoum)}, while Darfur accounts for {pct(y2_darfur)} and the Central Nile Corridor for "
        f"{pct(y2_central)}. This supports a cautious interpretation: Sudan's wartime political violence became "
        "more multi-regional by the second year, especially through Darfur and the Central Nile Corridor. The point "
        "is not that Khartoum became unimportant, but that it no longer dominated the wartime event geography to the "
        "same extent."
    )
    narrative_blocks.append(finding2a)

    finding2b = (
        "The diffusion indicators reinforce that nuance. The mean monthly active admin1 count rises from "
        f"{num(onset_admin1, 1)} during the war-onset phase to {num(y2_admin1, 3)} in the second war-year phase. The mean admin1 diffusion "
        f"score rises from {num(onset_diff)} to {num(y2_diff)} over the same phases. However, the pre-war baseline "
        f"diffusion score is {num(pre_diff)}, while the first war-year phase is {num(y1_diff)}. The correct reading is therefore "
        "not that violence was simply more geographically diffuse after April 2023 than before. Rather, the onset "
        "created stronger concentration, especially in Khartoum, and the second year re-diffused into a more "
        "multi-regional wartime geography. Reported fatality burden also shifted: in the second war-year phase, Darfur records "
        f"{whole(y2_darfur_fat)} reported fatalities in political violence events, and the Central Nile Corridor "
        f"records {whole(y2_central_fat)}. These reported fatality totals show why geography should be assessed with "
        "both event shares and fatality burden: a region's role in the war can look different depending on which "
        "measure is examined."
    )
    narrative_blocks.append(finding2b)

    finding3 = (
        "The third result is about civilian targeting. Across phases, the civilian-targeted share of political "
        f"violence is {pct(pre_civ_share)} in the pre-war baseline, {pct(onset_civ_share)} during the war-onset phase, "
        f"{pct(y1_civ_share)} in the first war-year phase, and {pct(y2_civ_share)} in the second war-year phase. The high pre-war share should "
        "not be misread as meaning that civilian impact was greater before the war. Pre-war political violence had "
        "a different event-type composition and far fewer events per day. In absolute terms, civilian-targeted "
        f"political violence became much larger after the war began; the second war-year phase alone records {whole(y2_civ_count)} "
        "civilian-targeted political violence events. The share fell during the battle-heavy onset and first year, "
        "then rose again in the second year. The most frequent post-war actor pair in the data is "
        f"{html.escape(str(top_pair))}, with {whole(top_pair_count)} events, but this is descriptive supporting "
        "evidence rather than a claim about strategy. The civilian targeting pattern is thus not a single linear "
        "trend. It combines a post-war increase in count with phase-specific changes in the composition of political "
        "violence."
    )
    narrative_blocks.append(finding3)

    support = (
        "Event-type composition helps interpret the civilian targeting pattern. Political violence after the war "
        "began includes large numbers of battles and explosions or remote violence, which can reduce the share of "
        "events coded as civilian targeting even while the absolute count of civilian-targeted events grows. For "
        "that reason, this report keeps three measures separate: event intensity, reported fatality burden, and "
        "civilian targeting. Figure 6 provides a supporting check on the changing event-type mix within political "
        "violence; it is not a substitute for the civilian targeting count-and-share comparison."
    )
    narrative_blocks.append(support)

    limitations = (
        "Several limitations follow from the data and design. ACLED records reported events, not every event that "
        "occurred. Reported fatalities are estimates and should not be interpreted as a verified death toll. Conflict "
        "reporting in Sudan may be affected by access constraints, communication disruptions, and source availability. "
        "The pre/post design is descriptive and does not establish causality. Region_group is a project-created "
        "classification, and the diffusion score is a project-created descriptive index. Finally, civilian targeting "
        "is based on ACLED's coding and should not be interpreted as the full universe of civilian harm. The report "
        "also works at the event level, so it does not measure displacement, starvation, disease, or other indirect "
        "consequences of the conflict. These limitations do not invalidate the patterns reported here, but they do "
        "define what the evidence can and cannot support."
    )
    narrative_blocks.append(limitations)

    conclusion = (
        "The evidence answers the research question cautiously. After 15 April 2023, Sudan's recorded political "
        "violence became far more intense and far more fatal in reported fatality terms. The onset was strongly "
        "Khartoum-centered, but the second year of war was more multi-regional, with Darfur and the Central Nile "
        "Corridor taking much larger shares of political violence events and reported fatalities. Civilian targeting "
        "also changed in a way that requires both counts and shares: the count rose sharply, while the share fell "
        "during the battle-heavy onset and first year before rising again in the second war-year phase. These patterns do not prove "
        "a causal effect of the April 2023 breakpoint, but they do describe a major transformation in the geography "
        "and civilian impact of Sudan's political violence as recorded by ACLED. Taken together, these findings show "
        "that the war changed not only the amount of recorded political violence, but also its spatial organization "
        "and civilian-targeting profile."
    )
    narrative_blocks.append(conclusion)

    word_count = count_words(narrative_blocks)

    abstract_html = section("Abstract", para(abstract))
    intro_html = section("Introduction", para(intro))
    methodology_html = section(
        "Data and Methodology",
        para(methodology)
        + (
            '<div class="callout"><strong>Methods note.</strong> All main findings are computed from '
            'Phase 3 tables in <code>outputs/tables/</code>. The analysis uses political violence events '
            'unless explicitly stated otherwise.</div>'
        ),
    )

    findings_html = (
        "<section><h2>Findings</h2>"
        "<h3>Finding 1: Political violence intensity and reported fatalities rose sharply after 15 April 2023.</h3>"
        + para(finding1)
        + figure_block(
            fig_divs[0],
            "Figure 1. Monthly political violence event counts and reported fatalities from ACLED political violence events. The dashed line marks the analytical breakpoint.",
            "figure-1",
        )
        + "<h3>Finding 2: The war onset was Khartoum-centered, but the second year became more multi-regional.</h3>"
        + para(finding2a)
        + figure_block(
            fig_divs[1],
            "Figure 2. Monthly regional share of political violence events. Shares are calculated within each month.",
            "figure-2",
        )
        + para(finding2b)
        + figure_block(
            fig_divs[2],
            "Figure 3. Monthly active admin1 count and diffusion score. Higher diffusion score means less concentration across admin1 units.",
            "figure-3",
        )
        + figure_block(
            fig_divs[3],
            "Figure 4. Regional shares of political violence events and reported fatalities within each conflict phase.",
            "figure-4",
        )
        + "<h3>Finding 3: Civilian targeting increased in count, but its share changed across phases.</h3>"
        + para(finding3)
        + figure_block(
            fig_divs[4],
            "Figure 5. Civilian-targeted political violence event counts and shares by region group and conflict phase.",
            "figure-5",
        )
        + "<h3>Supporting pattern: event-type composition</h3>"
        + para(support)
        + figure_block(
            fig_divs[5],
            "Figure 6. Event-type shares within political violence events by conflict phase.",
            "figure-6",
        )
        + "</section>"
    )

    limitations_html = section("Limitations", para(limitations))
    conclusion_html = section("Conclusion", para(conclusion))
    refs_html = (
        "<section><h2>References</h2><ol>"
        + "".join(
            f'<li>{html.escape(ref["label"])} <a href="{html.escape(ref["url"])}">{html.escape(ref["url"])}</a></li>'
            for ref in REFERENCES
        )
        + "</ol></section>"
    )

    css = """
    :root {
      --text: #1f2937;
      --muted: #5b677a;
      --rule: #d8dee9;
      --accent: #1d4ed8;
      --bg: #f8fafc;
      --panel: #ffffff;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Arial, Helvetica, sans-serif;
      line-height: 1.62;
    }
    header {
      background: #0f172a;
      color: white;
      padding: 54px 22px 42px;
      border-bottom: 5px solid var(--accent);
    }
    .wrap {
      max-width: 1100px;
      margin: 0 auto;
      padding: 0 22px;
    }
    main {
      max-width: 1100px;
      margin: 0 auto;
      padding: 34px 22px 58px;
      background: var(--panel);
      box-shadow: 0 20px 45px rgba(15, 23, 42, 0.08);
    }
    h1 {
      font-size: clamp(2rem, 4vw, 3.2rem);
      line-height: 1.08;
      margin: 0 0 14px;
      letter-spacing: 0;
    }
    .subtitle {
      max-width: 920px;
      font-size: 1.1rem;
      color: #dbeafe;
      margin: 0;
    }
    .meta {
      margin-top: 18px;
      color: #cbd5e1;
      font-size: 0.95rem;
    }
    section {
      border-top: 1px solid var(--rule);
      padding-top: 26px;
      margin-top: 30px;
    }
    section:first-child {
      border-top: 0;
      margin-top: 0;
    }
    h2 {
      font-size: 1.55rem;
      line-height: 1.25;
      margin: 0 0 12px;
      letter-spacing: 0;
    }
    h3 {
      font-size: 1.14rem;
      margin: 24px 0 8px;
      letter-spacing: 0;
    }
    p {
      margin: 0 0 14px;
    }
    a {
      color: var(--accent);
    }
    code {
      background: #eef2ff;
      border: 1px solid #dbeafe;
      border-radius: 4px;
      padding: 1px 4px;
      font-size: 0.92em;
    }
    .callout {
      border-left: 4px solid var(--accent);
      background: #eff6ff;
      padding: 14px 16px;
      margin: 18px 0 4px;
      color: #1e3a8a;
    }
    figure {
      margin: 26px 0 30px;
      padding: 12px 0 0;
      border-top: 1px solid #edf2f7;
    }
    figcaption {
      margin-top: 8px;
      color: var(--muted);
      font-size: 0.93rem;
    }
    ol {
      padding-left: 22px;
    }
    footer {
      color: var(--muted);
      font-size: 0.9rem;
      border-top: 1px solid var(--rule);
      margin-top: 34px;
      padding-top: 18px;
    }
    @media (max-width: 760px) {
      main { padding: 26px 14px 46px; }
      header { padding: 38px 14px 34px; }
      .wrap { padding: 0 14px; }
    }
    """

    html_text = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>From Capital Battle to Multi-Regional War</title>
  <style>{css}</style>
</head>
<body>
  <header>
    <div class="wrap">
      <h1>From Capital Battle to Multi-Regional War: Spatial Diffusion and Civilian Targeting in Sudan, 2022-2025</h1>
      <p class="subtitle">An ACLED data-driven analysis of political violence, reported fatalities, spatial diffusion, and civilian targeting before and after 15 April 2023.</p>
      <p class="meta">Primary dataset: ACLED Sudan event data. Main analytical subset: political violence events. Breakpoint: 2023-04-15.</p>
    </div>
  </header>
  <main>
    {abstract_html}
    {intro_html}
    {methodology_html}
    {findings_html}
    {limitations_html}
    {conclusion_html}
    {refs_html}
    <footer>
      Generated from project tables in <code>outputs/tables/</code>. Approximate analytical word count: {word_count}.
    </footer>
  </main>
</body>
</html>
"""
    references_included = [ref["label"] for ref in REFERENCES]
    return html_text, word_count, references_included


def main() -> int:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    tables = {
        name: read_table(filename)
        for name, filename in REQUIRED_TABLES.items()
    }

    fig_divs = figure_divs(tables)
    report_html, word_count, references_included = build_report(tables, fig_divs)
    # The bundled Plotly.js source includes a default topojson URL string. The report
    # does not use geo traces, so removing this default avoids an unnecessary CDN
    # reference while keeping the plotted figures self-contained.
    report_html = report_html.replace('dflt:"https://cdn.plot.ly/"', 'dflt:""')
    OUTPUT_PATH.write_text(report_html, encoding="utf-8")

    final_html = OUTPUT_PATH.read_text(encoding="utf-8")
    absolute_path_patterns = [
        r"[A-Za-z]:\\(?:Users|Program Files|Windows|tmp|Temp)\\",
        re.escape(str(PROJECT_ROOT)),
        "wxzisniubi",
    ]
    absolute_path_found = any(re.search(pattern, final_html) for pattern in absolute_path_patterns)
    cdn_present = "cdn.plot.ly" in final_html.lower()
    cdn_script_dependency = bool(re.search(r"<script[^>]+src=[\"'][^\"']*cdn\.plot\.ly", final_html, flags=re.I))
    qa_defense_present = "Q&A defense" in final_html
    confirmed_deaths_present = "confirmed deaths" in final_html.lower()
    diagnostics_path = TABLE_DIR / "report_generation_diagnostics.txt"
    diagnostics_lines = [
        "Report Generation Diagnostics",
        "=============================",
        "",
        "Output path: docs/index.html",
        f"docs/index.html exists: {OUTPUT_PATH.exists()}",
        f"File size: {OUTPUT_PATH.stat().st_size:,} bytes",
        f"Approximate analytical word count: {word_count}",
        f"Figures embedded: {len(fig_divs)}",
        f"cdn.plot.ly appears: {cdn_present}",
        f"External Plotly CDN script dependency: {cdn_script_dependency}",
        f"Absolute local Windows paths appear: {absolute_path_found}",
        f"Q&A defense appears: {qa_defense_present}",
        f"confirmed deaths appears: {confirmed_deaths_present}",
        "",
        "References included:",
    ]
    diagnostics_lines.extend(f"- {ref}" for ref in references_included)
    diagnostics_path.write_text("\n".join(diagnostics_lines) + "\n", encoding="utf-8")

    print(f"Output path: docs/index.html")
    print(f"docs/index.html exists: {OUTPUT_PATH.exists()}")
    print(f"File size: {OUTPUT_PATH.stat().st_size:,} bytes")
    print(f"Approximate analytical word count: {word_count}")
    print(f"Figures embedded: {len(fig_divs)}")
    print(f"cdn.plot.ly appears: {cdn_present}")
    print(f"External Plotly CDN script dependency: {cdn_script_dependency}")
    print(f"Absolute local Windows paths appear: {absolute_path_found}")
    print(f"Q&A defense appears: {qa_defense_present}")
    print(f"confirmed deaths appears: {confirmed_deaths_present}")
    print(f"Diagnostics path: outputs/tables/report_generation_diagnostics.txt")
    print("References included:")
    for ref in references_included:
        print(f"- {ref}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
