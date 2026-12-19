
from typing import Literal
from langchain_core.tools import tool

from app.tools.google_ads import (
    get_campaign_metrics,
    get_change_history
)

from app.tools.calculations import (
    compare_periods,
    summarize_metrics
)

from app.tools.contributions import calculate_contributions
from app.tools.ga4_analysis import compare_ga4
from app.tools.keyword_analysis import analyze_keywords


def build_tools(session_client):

    @tool
    def campaign_metrics(
        start_date: str,
        end_date: str
    ):
        """Calculate exact aggregate Google Ads metrics
        across all campaigns and devices for a date range.

        Use for single-period advertising analysis.
        For Search period comparisons use compare_ads.
        """

        rows = get_campaign_metrics(
            session_client,
            session_client,
            start_date,
            end_date
        )

        return {
            "client_id": session_client,
            "source": "ads_campaign_daily.json",
            "start_date": start_date,
            "end_date": end_date,
            "row_count": len(rows),
            "metrics": summarize_metrics(rows)
        }


    @tool
    def change_history(
        start_date: str,
        end_date: str
    ):
        """Retrieve recorded Google Ads configuration
        changes with exact event IDs and timestamps.

        Configuration changes establish what changed,
        not whether the change caused performance loss.

        Individual causal impact cannot be determined
        from change history alone.
        """

        return get_change_history(
            session_client,
            session_client,
            start_date,
            end_date
        )


    @tool
    def compare_ads(
        old_start: str,
        old_end: str,
        new_start: str,
        new_end: str
    ):
        """Calculate exact Search advertising metrics
        between two periods.

        Always use this tool for Search CPA comparisons,
        spending, clicks, impressions, conversions,
        conversion rates, CPC, CTR and ROAS.

        Use returned numerical values without
        estimating or recalculating them.
        """

        return compare_periods(
            session_client,
            session_client,
            old_start,
            old_end,
            new_start,
            new_end
        )


    @tool
    def contributions(
        old_start: str,
        old_end: str,
        new_start: str,
        new_end: str,
        group_by: Literal[
            "campaign_name", "device"
        ] = "campaign_name"
    ):
        """Calculate exact mathematical contributions
        to overall Search CPA changes.

        Use campaign_name for campaign analysis.
        Use device for device analysis.

        Returns spending effects, conversion effects,
        contribution shares, reconciliation results
        and exact source row IDs.

        Campaign and device breakdowns explain the same
        CPA change and must not be added together.

        Mathematical contributions do not establish
        business causation.
        """

        return calculate_contributions(
            session_client,
            session_client,
            old_start,
            old_end,
            new_start,
            new_end,
            group_by
        )


    @tool
    def compare_website(
        old_start: str,
        old_end: str,
        new_start: str,
        new_end: str,
        source: str = "google",
        medium: str = "cpc",
        landing_page: str | None = None
    ):
        """Calculate exact GA4 website metrics.

        This is the required tool for website traffic,
        source-medium and landing page analysis.

        For overall Google CPC traffic, use:
        source=google, medium=cpc, landing_page=None.

        For landing page analysis, call this tool
        separately for each relevant landing page.

        Use grouped_metrics for single periods or page discovery.

        Returns sessions, engaged sessions, engagement
        rate, conversions, revenue, conversions per
        session, revenue per session and source IDs.

        Null values mean unavailable data, not zero.

        Google CPC traffic is not necessarily Search-only.

        Landing page performance differences do not
        establish that a URL change caused CPA increases.
        """

        return compare_ga4(
            session_client,
            session_client,
            old_start,
            old_end,
            new_start,
            new_end,
            source,
            medium,
            landing_page
        )


    @tool
    def keyword_analysis(
        old_start: str,
        old_end: str,
        new_start: str,
        new_end: str,
        top_n: int = 5
    ):
        """Calculate exact Search keyword performance
        and CPA contributions between two periods.

        Always use this tool for keyword comparisons,
        rankings, spending changes and conversion changes.

        Use top_n=5 when asked for the top five groups.

        Report top_keywords_contribution,
        remaining_keywords_contribution,
        keyword_cpa_change and unexplained_remainder
        exactly as returned.

        Check keyword_coverage_matches_search before
        attributing keyword contributions to Search CPA.

        Do not estimate numerical contributions.
        """

        return analyze_keywords(
            session_client,
            session_client,
            old_start,
            old_end,
            new_start,
            new_end,
            top_n
        )


    @tool
    def grouped_metrics(
        start_date: str,
        end_date: str,
        dimension: Literal["landing_page", "source_medium", "campaign", "keyword", "device", "search"],
        filters: dict[str, str],
        share: Literal["spend", "clicks", "conversions", "impressions"] | None = None,
        device: str | None = None,
    ):
        """One period by group. GA4 always separates source and medium.
        For device shares the denominator includes all devices matching filters.
        """
        from app.tools.grouped import summarize_groups
        return summarize_groups(session_client, start_date, end_date, dimension,
                                filters, share, device)

    return [
        grouped_metrics,
        campaign_metrics,
        change_history,
        compare_ads,
        contributions,
        compare_website,
        keyword_analysis
    ]
