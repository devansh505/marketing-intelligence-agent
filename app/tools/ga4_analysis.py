
from math import fsum
from datetime import date

from app.tools.google_analytics import (
    get_ga4_traffic,
    get_landing_pages
)

from app.tools.calculations import (
    divide,
    percentage_change
)


def summarize_ga4(rows):

    if not rows:

        return {
            "sessions": None,
            "engaged_sessions": None,
            "engagement_rate_percent": None,
            "conversions": None,
            "revenue": None,
            "conversion_rate_percent": None,
            "revenue_per_session": None,
            "row_count": 0,
            "data_available": False,
            "row_ids": []
        }

    sessions = sum(
        r["sessions"] for r in rows
    )

    engaged_sessions = (
        sum(r["engaged_sessions"] for r in rows)
        if all(
            r.get("engaged_sessions") is not None
            for r in rows
        )
        else None
    )

    conversions = fsum(
        r["key_event_conversions"]
        for r in rows
    )

    revenue = fsum(
        r["purchase_revenue"]
        for r in rows
    )

    return {
        "sessions": sessions,

        "engaged_sessions": engaged_sessions,

        "engagement_rate_percent": (
            divide(engaged_sessions * 100, sessions)
            if engaged_sessions is not None
            else None
        ),

        "conversions": conversions,

        "revenue": revenue,

        "conversion_rate_percent": divide(
            conversions * 100, sessions
        ),

        "revenue_per_session": divide(
            revenue, sessions
        ),

        "row_count": len(rows),

        "data_available": True,

        "row_ids": [
            r["row_id"] for r in rows
        ]
    }


def period_days(start, end):

    return (
        date.fromisoformat(end)
        - date.fromisoformat(start)
    ).days + 1


def compare_ga4(
    session_client, requested_client,
    old_start, old_end, new_start, new_end,
    source="google", medium="cpc",
    landing_page=None
):

    if landing_page is None:

        tool = get_ga4_traffic

        filename = "ga4_source_medium.json"

    else:

        tool = get_landing_pages

        filename = "ga4_landing_page.json"

    old_rows = tool(
        session_client, requested_client,
        old_start, old_end
    )

    new_rows = tool(
        session_client, requested_client,
        new_start, new_end
    )

    def matches(row):

        return (
            row["session_source"] == source
            and row["session_medium"] == medium
            and (
                landing_page is None
                or row["landing_page"] == landing_page
            )
        )

    old_rows = [
        r for r in old_rows if matches(r)
    ]

    new_rows = [
        r for r in new_rows if matches(r)
    ]

    old = summarize_ga4(old_rows)

    new = summarize_ga4(new_rows)

    metric_keys = [
        "sessions",
        "engaged_sessions",
        "engagement_rate_percent",
        "conversions",
        "revenue",
        "conversion_rate_percent",
        "revenue_per_session"
    ]

    changes = {
        key: percentage_change(old[key], new[key])
        for key in metric_keys
    }

    absolute_changes = {
        key: (
            new[key] - old[key]
            if old[key] is not None
            and new[key] is not None
            else None
        )
        for key in metric_keys
    }

    old_days = period_days(
        old_start, old_end
    )

    new_days = period_days(
        new_start, new_end
    )

    warnings = [
        "GA4 and Ads measure conversions differently.",

        "Google CPC traffic is not necessarily Search-only.",

        "Key event conversions per session are not "
        "necessarily the percentage of sessions that converted.",

        "Observed performance differences do not establish causation."
    ]

    if not old_rows:

        warnings.append(
            "No matching records in the previous period. "
            "Metrics are unavailable, not zero."
        )

    if not new_rows:

        warnings.append(
            "No matching records in the current period. "
            "Metrics are unavailable, not zero."
        )

    if (
        old["engaged_sessions"] is None
        or new["engaged_sessions"] is None
    ):

        warnings.append(
            "Engagement metrics are unavailable "
            "for one or both periods."
        )

    if old_days != new_days:

        warnings.append(
            "Comparison periods have different lengths. "
            "Raw totals may not be directly comparable."
        )

    return {
        "tool": "compare_ga4",

        "client_id": requested_client,

        "source": filename,

        "status": (
            "success"
            if old_rows and new_rows
            else "partial_data"
            if old_rows or new_rows
            else "cannot be determined"
        ),

        "filters": {
            "session_source": source,
            "session_medium": medium,
            "landing_page": landing_page
        },

        "previous_period": [
            old_start, old_end
        ],

        "current_period": [
            new_start, new_end
        ],

        "previous_period_days": old_days,

        "current_period_days": new_days,

        "equal_period_lengths": (
            old_days == new_days
        ),

        "previous_metrics": old,

        "current_metrics": new,

        "percentage_changes": changes,

        "absolute_changes": absolute_changes,

        "formulas": {
            "engagement_rate_percent":
                "100 * engaged_sessions / sessions",

            "conversion_rate_percent":
                "100 * conversions / sessions",

            "revenue_per_session":
                "revenue / sessions",

            "percentage_change":
                "100 * (new - old) / old",

            "absolute_change":
                "new - old"
        },

        "warnings": warnings
    }
