from math import fsum
from app.tools.google_ads import get_campaign_metrics


def divide(a, b):
    return a / b if b else None


def summarize_metrics(rows):
    cost = fsum(row["cost"] for row in rows)
    clicks = sum(row["clicks"] for row in rows)
    impressions = sum(row["impressions"] for row in rows)
    conversions = fsum(row["conversions"] for row in rows)
    value = fsum(row["conversions_value"] for row in rows)

    return {
        "spend": cost,
        "clicks": clicks,
        "impressions": impressions,
        "conversions": conversions,
        "conversion_value": value,
        "cpa": divide(cost, conversions),
        "cpc": divide(cost, clicks),
        "ctr_percent": divide(clicks * 100, impressions),
        "conversion_rate_percent": divide(conversions * 100, clicks),
        "roas": divide(value, cost),
        "row_ids": [row["row_id"] for row in rows]
    }

def percentage_change(old, new):
    if old is None or new is None or old == 0:
        return None

    return ((new - old) / old) * 100


def compare_periods(
    session_client,
    requested_client,
    old_start,
    old_end,
    new_start,
    new_end
):
    old_rows = get_campaign_metrics(
        session_client, requested_client,
        old_start, old_end
    )

    new_rows = get_campaign_metrics(
        session_client, requested_client,
        new_start, new_end
    )

    old_rows = [
        row for row in old_rows
        if row["campaign_type"] == "SEARCH"
    ]

    new_rows = [
        row for row in new_rows
        if row["campaign_type"] == "SEARCH"
    ]

    old = summarize_metrics(old_rows)
    new = summarize_metrics(new_rows)

    changes = {}

    for key in old:
        if key != "row_ids":
            changes[key] = percentage_change(
                old[key], new[key]
            )

    return {
        "client_id": requested_client,
        "source": "ads_campaign_daily.json",
        "tool": "compare_periods",
        "filter": {"campaign_type": "SEARCH"},
        "previous_period": [old_start, old_end],
        "current_period": [new_start, new_end],
        "previous_metrics": old,
        "current_metrics": new,
        "percentage_changes": changes,
        "formulas": {
            "cpa": "sum(cost) / sum(conversions)",
            "cpc": "sum(cost) / sum(clicks)",
            "ctr_percent": "100 * clicks / impressions",
            "conversion_rate_percent":
                "100 * conversions / clicks",
            "percentage_change":
                "100 * (new - old) / old"
        }
    }