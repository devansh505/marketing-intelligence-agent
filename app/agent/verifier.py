import json

from math import fsum, isclose

from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    ToolMessage
)

from app.tools.google_ads import (
    get_campaign_metrics,
    get_keyword_metrics,
    get_change_history
)

from app.tools.google_analytics import (
    get_ga4_traffic,
    get_landing_pages
)


def equal(actual, expected):

    if actual is None or expected is None:
        return actual is expected

    if isinstance(actual, bool) or isinstance(expected, bool):
        return actual == expected

    if isinstance(actual, (int, float)) and isinstance(
        expected, (int, float)
    ):
        return isclose(
            actual,
            expected,
            rel_tol=1e-8,
            abs_tol=1e-8
        )

    return actual == expected


def ratio(a, b):

    return a / b if b else None


def change(old, new):

    if old is None or new is None or old == 0:
        return None

    return 100 * (new - old) / old


def check(errors, name, actual, expected):

    if not equal(actual, expected):

        errors.append({
            "field": name,
            "reported": actual,
            "expected": expected
        })


def ads_totals(rows):

    spend = fsum(r["cost"] for r in rows)

    conversions = fsum(
        r["conversions"] for r in rows
    )

    clicks = sum(r["clicks"] for r in rows)

    impressions = sum(
        r["impressions"] for r in rows
    )

    value = fsum(
        r["conversions_value"] for r in rows
    )

    return {
        "spend": spend,
        "conversions": conversions,
        "clicks": clicks,
        "impressions": impressions,
        "conversion_value": value,
        "cpa": ratio(spend, conversions),
        "cpc": ratio(spend, clicks),
        "ctr_percent": ratio(
            clicks * 100, impressions
        ),
        "conversion_rate_percent": ratio(
            conversions * 100, clicks
        ),
        "roas": ratio(value, spend),
        "row_ids": sorted(
            r["row_id"] for r in rows
        )
    }


def ga4_totals(rows):

    keys = [
        "sessions",
        "engaged_sessions",
        "engagement_rate_percent",
        "conversions",
        "revenue",
        "conversion_rate_percent",
        "revenue_per_session"
    ]

    if not rows:

        result = {
            key: None for key in keys
        }

        result.update({
            "row_count": 0,
            "data_available": False,
            "row_ids": []
        })

        return result

    sessions = sum(
        r["sessions"] for r in rows
    )

    conversions = fsum(
        r["key_event_conversions"]
        for r in rows
    )

    revenue = fsum(
        r["purchase_revenue"]
        for r in rows
    )

    engaged = (
        sum(r["engaged_sessions"] for r in rows)
        if all(
            r.get("engaged_sessions") is not None
            for r in rows
        )
        else None
    )

    return {
        "sessions": sessions,
        "engaged_sessions": engaged,
        "conversions": conversions,
        "revenue": revenue,

        "engagement_rate_percent": (
            ratio(engaged * 100, sessions)
            if engaged is not None
            else None
        ),

        "conversion_rate_percent": ratio(
            conversions * 100, sessions
        ),

        "revenue_per_session": ratio(
            revenue, sessions
        ),

        "row_count": len(rows),

        "data_available": True,

        "row_ids": sorted(
            r["row_id"] for r in rows
        )
    }


def verify_metrics(
    errors, prefix, reported, expected
):

    for key, value in expected.items():

        if key not in reported:

            errors.append({
                "field": f"{prefix}.{key}",
                "error": "Missing field"
            })

            continue

        actual = reported[key]

        if key == "row_ids":
            actual = sorted(actual)

        check(
            errors,
            f"{prefix}.{key}",
            actual,
            value
        )


def verify_changes(
    errors, reported, old, new
):

    for key, actual in reported.items():

        if key not in old or key not in new:
            continue

        check(
            errors,
            f"percentage_changes.{key}",
            actual,
            change(old[key], new[key])
        )


def search_rows(client, start, end):

    return [
        row for row in get_campaign_metrics(
            client, client, start, end
        )
        if row["campaign_type"] == "SEARCH"
    ]


def verify_ads(client, args, data, errors):

    old_rows = search_rows(
        client,
        args["old_start"],
        args["old_end"]
    )

    new_rows = search_rows(
        client,
        args["new_start"],
        args["new_end"]
    )

    old = ads_totals(old_rows)
    new = ads_totals(new_rows)

    verify_metrics(
        errors,
        "previous_metrics",
        data["previous_metrics"],
        old
    )

    verify_metrics(
        errors,
        "current_metrics",
        data["current_metrics"],
        new
    )

    verify_changes(
        errors,
        data.get("percentage_changes", {}),
        old,
        new
    )

    return old_rows, new_rows, old, new


def verify_contributions(
    client, args, data, errors
):

    old_rows, new_rows, old, new = verify_ads(
        client, args, data, errors
    )

    if not old["conversions"] or not new["conversions"]:
        return

    group_by = args.get(
        "group_by", "campaign_name"
    )

    total = new["cpa"] - old["cpa"]

    expected_groups = {
        row[group_by]
        for row in old_rows + new_rows
    }

    actual_groups = [
        group["group"]
        for group in data["groups"]
    ]

    check(
        errors,
        "groups",
        sorted(actual_groups),
        sorted(expected_groups)
    )

    contributions = []

    for group in data["groups"]:

        name = group["group"]

        before = ads_totals([
            row for row in old_rows
            if row[group_by] == name
        ])

        after = ads_totals([
            row for row in new_rows
            if row[group_by] == name
        ])

        verify_metrics(
            errors,
            f"{name}.previous",
            group["previous"],
            before
        )

        verify_metrics(
            errors,
            f"{name}.current",
            group["current"],
            after
        )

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

        verify_changes(errors, group["percentage_changes"], before, after)
        contribution = (
            spend_effect + conversion_effect
        )

        contributions.append(contribution)

        check(
            errors,
            f"{name}.spend_effect",
            group["spend_effect"],
            spend_effect
        )

        check(
            errors,
            f"{name}.conversion_effect",
            group["conversion_effect"],
            conversion_effect
        )

        check(
            errors,
            f"{name}.contribution",
            group["contribution"],
            contribution
        )

        check(
            errors,
            f"{name}.contribution_share_percent",
            group["contribution_share_percent"],
            ratio(contribution * 100, total)
        )

    spend_effect = (new["spend"] - old["spend"]) / old["conversions"]
    check(errors, "total_spend_effect", data["total_spend_effect"], spend_effect)
    check(errors, "total_conversion_effect", data["total_conversion_effect"], total - spend_effect)
    explained = fsum(contributions)

    check(
        errors,
        "total_change",
        data["total_change"],
        total
    )

    check(
        errors,
        "explained_change",
        data["explained_change"],
        explained
    )

    check(
        errors,
        "unexplained_remainder",
        data["unexplained_remainder"],
        total - explained
    )


def verify_ga4(client, args, data, errors):

    page = args.get("landing_page")

    loader = (
        get_landing_pages
        if page is not None
        else get_ga4_traffic
    )

    def rows(start, end):

        return [
            row for row in loader(
                client, client, start, end
            )
            if row["session_source"] == args.get(
                "source", "google"
            )
            and row["session_medium"] == args.get(
                "medium", "cpc"
            )
            and (
                page is None
                or row["landing_page"] == page
            )
        ]

    old = ga4_totals(
        rows(args["old_start"], args["old_end"])
    )

    new = ga4_totals(
        rows(args["new_start"], args["new_end"])
    )

    verify_metrics(
        errors,
        "previous_metrics",
        data["previous_metrics"],
        old
    )

    verify_metrics(
        errors,
        "current_metrics",
        data["current_metrics"],
        new
    )

    verify_changes(
        errors,
        data["percentage_changes"],
        old,
        new
    )


def verify_keywords(client, args, data, errors):

    old_search = search_rows(
        client,
        args["old_start"],
        args["old_end"]
    )

    new_search = search_rows(
        client,
        args["new_start"],
        args["new_end"]
    )

    search_ids = {
        row["campaign_id"]
        for row in old_search + new_search
    }

    def keyword_rows(start, end):

        return [
            row for row in get_keyword_metrics(
                client, client, start, end
            )
            if row["campaign_id"] in search_ids
        ]

    old_rows = keyword_rows(
        args["old_start"], args["old_end"]
    )

    new_rows = keyword_rows(
        args["new_start"], args["new_end"]
    )

    old = ads_totals(old_rows)
    new = ads_totals(new_rows)

    verify_metrics(
        errors,
        "previous_keyword_metrics",
        data["previous_keyword_metrics"],
        old
    )

    verify_metrics(
        errors,
        "current_keyword_metrics",
        data["current_keyword_metrics"],
        new
    )

    old_campaign = ads_totals(old_search)
    new_campaign = ads_totals(new_search)

    verify_metrics(
        errors,
        "previous_search_metrics",
        data["previous_search_metrics"],
        old_campaign
    )

    verify_metrics(
        errors,
        "current_search_metrics",
        data["current_search_metrics"],
        new_campaign
    )

    coverage = all(
        abs(a[key] - b[key]) < 0.01
        for a, b in [
            (old, old_campaign),
            (new, new_campaign)
        ]
        for key in ["spend", "conversions"]
    )

    check(
        errors,
        "keyword_coverage_matches_search",
        data["keyword_coverage_matches_search"],
        coverage
    )

    if not old["conversions"] or not new["conversions"]:
        return

    def key(row):

        return (
            row["campaign_id"],
            row["campaign_name"],
            row["ad_group"],
            row["keyword"],
            row["match_type"],
            row["device"]
        )

    groups = {
        key(row)
        for row in old_rows + new_rows
    }

    expected = {}

    for group in groups:

        before = ads_totals([
            row for row in old_rows
            if key(row) == group
        ])

        after = ads_totals([
            row for row in new_rows
            if key(row) == group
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

        expected[group] = (
            spend_effect + conversion_effect
        )

    ranked = sorted(
        expected,
        key=lambda group: (
            -expected[group], group
        )
    )

    limit = max(
        1, min(int(args.get("top_n", 5)), 20)
    )

    top = ranked[:limit]

    actual_top = []

    for item in data["top_keywords"]:

        group = (
            item["campaign_id"],
            item["campaign"],
            item["ad_group"],
            item["keyword"],
            item["match_type"],
            item["device"]
        )

        actual_top.append(group)
        for label, rows in (("previous", old_rows), ("current", new_rows)):
            verify_metrics(errors, f"{group}.{label}", item[label],
                           ads_totals([row for row in rows if key(row) == group]))

        check(
            errors,
            f"{group}.contribution",
            item["contribution"],
            expected.get(group)
        )

    check(
        errors,
        "top_keyword_groups",
        actual_top,
        top
    )

    top_total = fsum(
        expected[group] for group in top
    )

    explained = fsum(expected.values())

    total = new["cpa"] - old["cpa"]

    check(
        errors,
        "top_keywords_contribution",
        data["top_keywords_contribution"],
        top_total
    )

    check(
        errors,
        "remaining_keywords_contribution",
        data["remaining_keywords_contribution"],
        explained - top_total
    )

    check(
        errors,
        "keyword_cpa_change",
        data["keyword_cpa_change"],
        total
    )

    check(
        errors,
        "explained_change",
        data["explained_change"],
        explained
    )

    check(
        errors,
        "unexplained_remainder",
        data["unexplained_remainder"],
        total - explained
    )


def verify_campaign_metrics(client, args, data, errors):
    rows = get_campaign_metrics(client, client, args["start_date"], args["end_date"])
    check(errors, "row_count", data["row_count"], len(rows))
    verify_metrics(errors, "metrics", data["metrics"], ads_totals(rows))


def verify_change_history(client, args, data, errors):
    expected = get_change_history(client, client, args["start_date"], args["end_date"])
    if not isinstance(data, list):
        errors.append({"error": "Invalid change history output"})
        return
    check(errors, "change_event_count", len(data), len(expected))
    check(errors, "change_history_records",
          sorted(data, key=lambda row: row["change_event_id"]),
          sorted(expected, key=lambda row: row["change_event_id"]))


def verify_grouped(client, args, data, errors):
    from app.tools.grouped import DIMENSIONS
    dimension = args["dimension"]
    filename, keys = DIMENSIONS[dimension]
    loader = {"landing_page": get_landing_pages, "source_medium": get_ga4_traffic,
              "keyword": get_keyword_metrics}.get(dimension, get_campaign_metrics)
    rows = loader(client, client, args["start_date"], args["end_date"])
    selected = [r for r in rows if all(str(r[k]).casefold() == v.casefold()
                                      for k, v in args["filters"].items())]
    expected = {tuple(r[k] for k in keys) for r in selected
                if not args.get("device") or r["device"] == args["device"]}
    check(errors, "groups", {tuple(g["key"]) for g in data["groups"]}, expected)
    check(errors, "group count", len(data["groups"]), len(expected))
    check(errors, "source", data["source"], filename)
    share = args.get("share")
    if share and selected:
        totals = ads_totals(selected)
        verify_metrics(errors, "denominator", data["denominator"], totals)
    for group in data["groups"]:
        records = [r for r in selected if [r[k] for k in keys] == group["key"]]
        metrics = ga4_totals(records) if loader in (get_landing_pages, get_ga4_traffic) else ads_totals(records)
        if share:
            metrics["share_percent"] = ratio(metrics[share] * 100, totals[share])
        verify_metrics(errors, str(group["key"]), group["metrics"], metrics)


VERIFIERS = {
    "grouped_metrics": verify_grouped,
    "campaign_metrics": verify_campaign_metrics,
    "change_history": verify_change_history,
    "compare_ads": verify_ads,
    "contributions": verify_contributions,
    "compare_website": verify_ga4,
    "keyword_analysis": verify_keywords
}


def verify_tool_result(client, name, args, data):
    errors = []
    if name not in VERIFIERS:
        return {"tool": name, "status": "not_checked", "errors": []}
    try:
        if name == "change_history":
            verify_change_history(client, args, data, errors)
        else:
            if not isinstance(data, dict):
                raise ValueError("Invalid tool output")
            # Replay also covers provenance, formulas, missing fields and status.
            # The independent raw-row checks below catch calculation defects.
            from app.agent.tools import build_tools
            tool = next(t for t in build_tools(client) if t.name == name)
            expected = tool.invoke(args)
            if data != expected:
                errors.append({"error": "Result differs from executed query"})
            if data.get("status") == "cannot be determined":
                if errors:
                    return {"tool": name, "status": "failed", "errors": errors}
                if "client_id" in data and data["client_id"] != client:
                    return {"tool": name, "status": "failed", "errors": [{"error": "Client mismatch"}]}
                return {"tool": name, "status": "insufficient_data", "errors": []}
            check(errors, "client_id", data.get("client_id"), client)
            VERIFIERS[name](client, args, data, errors)
            if name == "grouped_metrics" and not data["groups"] and not errors:
                return {"tool": name, "status": "insufficient_data", "errors": []}
    except Exception as exc:
        errors.append({"error": type(exc).__name__})
    return {"tool": name, "status": "failed" if errors else "passed", "errors": errors}


def verify_messages(client, messages):

    start = 0

    for index, message in enumerate(messages):

        if isinstance(message, HumanMessage):
            start = index

    calls = {}
    results = []

    for message in messages[start:]:

        if isinstance(message, AIMessage):

            for call in message.tool_calls:

                calls[call["id"]] = call

        elif isinstance(message, ToolMessage):

            call = calls.get(
                message.tool_call_id, {}
            )

            name = call.get(
                "name", message.name
            )

            if not call or message.name != name or getattr(message, "status", None) == "error":

                results.append({
                    "tool": name,
                    "status": "failed",
                    "errors": [
                        {"error": "Tool execution failed"}
                    ]
                })

                continue

            try:

                data = json.loads(message.content) if isinstance(message.content, str) else message.content

            except (ValueError, TypeError):

                results.append({
                    "tool": name,
                    "status": "failed",
                    "errors": [
                        {"error": "Unreadable tool result"}
                    ]
                })

                continue

            results.append(
                verify_tool_result(
                    client,
                    name,
                    call.get("args", {}),
                    data
                )
            )

    passed = sum(
        r["status"] == "passed"
        for r in results
    )

    failed = sum(
        r["status"] == "failed"
        for r in results
    )

    return {
        "status": (
            "failed" if failed
            else "passed" if passed
            else "not_checked"
        ),
        "passed": passed,
        "failed": failed,
        "results": results
    }