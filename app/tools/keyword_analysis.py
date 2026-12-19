
from math import fsum

from app.tools.google_ads import (
    get_keyword_metrics,
    get_campaign_metrics
)

from app.tools.calculations import (
    summarize_metrics,
    percentage_change
)


def analyze_keywords(
    session_client,
    requested_client,
    old_start,
    old_end,
    new_start,
    new_end,
    top_n=5
):

    old_rows = get_keyword_metrics(
        session_client, requested_client,
        old_start, old_end
    )

    new_rows = get_keyword_metrics(
        session_client, requested_client,
        new_start, new_end
    )

    old_campaigns = get_campaign_metrics(
        session_client, requested_client,
        old_start, old_end
    )

    new_campaigns = get_campaign_metrics(
        session_client, requested_client,
        new_start, new_end
    )

    old_campaigns = [
        r for r in old_campaigns
        if r["campaign_type"] == "SEARCH"
    ]

    new_campaigns = [
        r for r in new_campaigns
        if r["campaign_type"] == "SEARCH"
    ]

    search_ids = {
        r["campaign_id"]
        for r in old_campaigns + new_campaigns
    }

    old_rows = [
        r for r in old_rows
        if r["campaign_id"] in search_ids
    ]

    new_rows = [
        r for r in new_rows
        if r["campaign_id"] in search_ids
    ]

    old = summarize_metrics(old_rows)
    new = summarize_metrics(new_rows)

    old_search = summarize_metrics(old_campaigns)
    new_search = summarize_metrics(new_campaigns)

    if not old["conversions"] or not new["conversions"]:
        return {
            "status": "cannot be determined",
            "reason": "Zero keyword conversions"
        }

    def group_key(row):
        return (
            row["campaign_id"],
            row["campaign_name"],
            row["ad_group"],
            row["keyword"],
            row["match_type"],
            row["device"]
        )

    groups = sorted({
        group_key(r)
        for r in old_rows + new_rows
    })

    results = []

    for group in groups:

        before = summarize_metrics([
            r for r in old_rows
            if group_key(r) == group
        ])

        after = summarize_metrics([
            r for r in new_rows
            if group_key(r) == group
        ])

        spend_effect = (
            after["spend"] - before["spend"]
        ) / old["conversions"]

        conversion_effect = (
            -new["spend"]
            * (
                after["conversions"]
                - before["conversions"]
            )
            / (
                old["conversions"]
                * new["conversions"]
            )
        )

        contribution = (
            spend_effect + conversion_effect
        )

        changes = {
            key: percentage_change(
                before[key], after[key]
            )
            for key in before
            if key != "row_ids"
        }

        absolute_changes = {
            key: (
                after[key] - before[key]
                if before[key] is not None
                and after[key] is not None
                else None
            )
            for key in before
            if key != "row_ids"
        }

        results.append({
            "campaign_id": group[0],
            "campaign": group[1],
            "ad_group": group[2],
            "keyword": group[3],
            "match_type": group[4],
            "device": group[5],

            "previous": before,
            "current": after,

            "percentage_changes": changes,
            "absolute_changes": absolute_changes,

            "spend_effect": spend_effect,
            "conversion_effect": conversion_effect,
            "contribution": contribution
        })

    results.sort(
        key=lambda r: r["contribution"],
        reverse=True
    )

    total_change = new["cpa"] - old["cpa"]

    explained = fsum(
        r["contribution"] for r in results
    )

    limit = max(1, min(int(top_n), 20))

    top = results[:limit]

    top_contribution = fsum(
        r["contribution"] for r in top
    )

    coverage_matches = all(
        abs(keyword[key] - campaign[key]) < 0.01
        for keyword, campaign in [
            (old, old_search),
            (new, new_search)
        ]
        for key in ["spend", "conversions"]
    )

    search_change = (
        new_search["cpa"] - old_search["cpa"]
        if old_search["cpa"] is not None
        and new_search["cpa"] is not None
        else None
    )

    warnings = [
        "Keywords are grouped by campaign, ad group, "
        "keyword, match type and device."
    ]

    if not coverage_matches:
        warnings.append(
            "Keyword totals do not match Search campaign "
            "totals. Contributions explain keyword-level "
            "CPA change, not the entire Search CPA change."
        )

    return {
        "tool": "analyze_keywords",
        "client_id": requested_client,

        "source": "ads_keyword_daily.json",
        "comparison_source": "ads_campaign_daily.json",

        "previous_period": [old_start, old_end],
        "current_period": [new_start, new_end],

        "previous_keyword_metrics": old,
        "current_keyword_metrics": new,

        "previous_search_metrics": old_search,
        "current_search_metrics": new_search,

        "keyword_cpa_change": total_change,
        "search_cpa_change": search_change,

        "keyword_coverage_matches_search": coverage_matches,

        "total_keyword_groups": len(results),

        "explained_change": explained,

        "unexplained_remainder": (
            total_change - explained
        ),

        "top_keywords_contribution": top_contribution,

        "remaining_keywords_contribution": (
            explained - top_contribution
        ),

        "top_keywords": top,

        "formulas": {
            "cpa": "spend / conversions",

            "spend_effect":
                "(new_group_spend - old_group_spend)"
                " / old_total_conversions",

            "conversion_effect":
                "-new_total_spend * conversion_change"
                " / (old_total_conversions"
                " * new_total_conversions)",

            "contribution":
                "spend_effect + conversion_effect"
        },

        "warnings": warnings
    }
