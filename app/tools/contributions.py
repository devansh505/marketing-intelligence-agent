from math import fsum, isclose

from app.tools.google_ads import get_campaign_metrics

from app.tools.calculations import (
    summarize_metrics,
    percentage_change,
    divide
)


def calculate_contributions(
    session_client,
    requested_client,
    old_start,
    old_end,
    new_start,
    new_end,
    group_by="campaign_name"
):

    aliases = {
        "campaign": "campaign_name",
        "campaigns": "campaign_name",
        "campaign_name": "campaign_name",
        "device": "device",
        "devices": "device"
    }

    group_by = aliases.get(group_by.strip().lower())

    if group_by is None:
        raise ValueError(
            "Invalid grouping. Use campaign_name or device."
        )

    old_rows = get_campaign_metrics(
        session_client,
        requested_client,
        old_start,
        old_end
    )

    new_rows = get_campaign_metrics(
        session_client,
        requested_client,
        new_start,
        new_end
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

    if not old_rows or not new_rows:

        return {
            "status": "cannot be determined",
            "reason": "Missing Search records in one or both periods",
            "previous_period": [old_start, old_end],
            "current_period": [new_start, new_end],
            "source": "ads_campaign_daily.json"
        }

    if not old["conversions"] or not new["conversions"]:

        return {
            "status": "cannot be determined",
            "reason": "Zero total conversions",
            "previous_period": [old_start, old_end],
            "current_period": [new_start, new_end],
            "source": "ads_campaign_daily.json"
        }

    total_change = new["cpa"] - old["cpa"]

    groups = sorted({
        row[group_by]
        for row in old_rows + new_rows
    })

    results = []

    for group in groups:

        before = summarize_metrics([
            row for row in old_rows
            if row[group_by] == group
        ])

        after = summarize_metrics([
            row for row in new_rows
            if row[group_by] == group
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

        percentage_changes = {
            key: percentage_change(
                before[key],
                after[key]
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

        contribution_share = divide(
            contribution * 100,
            total_change
        )

        results.append({

            "group": group,

            "previous": before,

            "current": after,

            "percentage_changes": percentage_changes,

            "absolute_changes": absolute_changes,

            "spend_effect": spend_effect,

            "conversion_effect": conversion_effect,

            "contribution": contribution,

            "contribution_share_percent":
                contribution_share,

            "source": "ads_campaign_daily.json",

            "filters": {
                "campaign_type": "SEARCH",
                group_by: group
            },

            "previous_row_count": len(
                before["row_ids"]
            ),

            "current_row_count": len(
                after["row_ids"]
            )
        })

    explained = fsum(
        row["contribution"]
        for row in results
    )

    total_spend_effect = fsum(
        row["spend_effect"]
        for row in results
    )

    total_conversion_effect = fsum(
        row["conversion_effect"]
        for row in results
    )

    remainder = total_change - explained

    reconciled = isclose(
        total_change,
        explained,
        rel_tol=1e-9,
        abs_tol=1e-9
    )

    overall_percentage_changes = {
        key: percentage_change(
            old[key],
            new[key]
        )
        for key in old
        if key != "row_ids"
    }

    overall_absolute_changes = {
        key: (
            new[key] - old[key]
            if old[key] is not None
            and new[key] is not None
            else None
        )
        for key in old
        if key != "row_ids"
    }

    warnings = [
        "Contributions explain mathematical changes in CPA.",
        "Mathematical contributions do not establish business causation.",
        "Campaign and device contributions are separate breakdowns of the same CPA change.",
        "Contribution shares may be negative or exceed 100 percent when effects offset each other."
    ]

    if not reconciled:

        warnings.append(
            "Contribution reconciliation failed."
        )

    return {

        "status": "success" if reconciled else "warning",

        "tool": "calculate_contributions",

        "client_id": requested_client,

        "source": "ads_campaign_daily.json",

        "filter": {
            "campaign_type": "SEARCH"
        },

        "group_by": group_by,

        "previous_period": [
            old_start,
            old_end
        ],

        "current_period": [
            new_start,
            new_end
        ],

        "previous_metrics": old,

        "current_metrics": new,

        "percentage_changes":
            overall_percentage_changes,

        "absolute_changes":
            overall_absolute_changes,

        "previous_cpa": old["cpa"],

        "current_cpa": new["cpa"],

        "cpa_percentage_change": percentage_change(
            old["cpa"],
            new["cpa"]
        ),

        "total_change": total_change,

        "total_spend_effect": total_spend_effect,

        "total_conversion_effect":
            total_conversion_effect,

        "explained_change": explained,

        "unexplained_remainder": remainder,

        "verification": {

            "check": "Contribution reconciliation",

            "expected": total_change,

            "calculated": explained,

            "difference": remainder,

            "passed": reconciled
        },

        "formulas": {

            "cpa":
                "sum(cost) / sum(conversions)",

            "percentage_change":
                "100 * (new - old) / old",

            "absolute_change":
                "new - old",

            "spend_effect":
                "(new_group_spend - old_group_spend)"
                " / old_total_conversions",

            "conversion_effect":
                "-new_total_spend * "
                "(new_group_conversions - old_group_conversions)"
                " / (old_total_conversions * new_total_conversions)",

            "contribution":
                "spend_effect + conversion_effect",

            "contribution_share_percent":
                "100 * contribution / total_change",

            "unexplained_remainder":
                "total_change - sum(group_contributions)"
        },

        "groups": sorted(
            results,
            key=lambda row: row["contribution"],
            reverse=True
        ),

        "warnings": warnings
    }