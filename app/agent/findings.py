
import json
import re
from datetime import date

from langchain_core.messages import (
    HumanMessage,
    ToolMessage
)

from app.agent.renderer import number


def collect_results(messages):

    start = 0

    for index, message in enumerate(messages):

        if isinstance(message, HumanMessage):
            start = index

    results = []

    for message in messages[start:]:

        if not isinstance(message, ToolMessage):
            continue

        if getattr(message, "status", None) == "error":
            continue

        try:

            data = (
                json.loads(message.content)
                if isinstance(message.content, str)
                else message.content
            )

        except (ValueError, TypeError):

            continue

        results.append((message.name, data))

    return results


def counting_assessment(tools, question=""):
    """Explain a counting edit using the verified comparison and its event window."""
    ads = next((t["data"] for t in tools if t["name"] == "compare_ads"), None)
    if not ads:
        return ""
    old, new = ads["previous_period"], ads["current_period"]
    events = next((t["data"] for t in tools if t["name"] == "change_history"
                   and t["args"]["start_date"] <= new[0] and t["args"]["end_date"] >= new[1]), None)
    if events is None:
        return ""
    window = [e for e in events if new[0] <= e["timestamp_utc"][:10] <= new[1]]
    weekdays = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
    day = next((i for i, name in enumerate(weekdays) if re.search(rf"\b{name}\b", question, re.I)), None)
    edits = [e for e in window if e["change_type"] == "COUNTING_TYPE"
             and (day is None or date.fromisoformat(e["timestamp_utc"][:10]).weekday() == day)]
    if not edits:
        if not question:
            return ""
        when = f" on {weekdays[day]} (UTC)" if day is not None else ""
        return (f"No matching conversion counting edit was recorded{when} "
                f"between {new[0]} and {new[1]}. The change history does not support that explanation.")
    before, after = ads["previous_metrics"], ads["current_metrics"]
    if not before["row_ids"] or not after["row_ids"]:
        return ""
    lines = [
        "**Cannot be determined.** The weekly data cannot isolate the effect of the counting change on Search CPA.",
        f"Search recorded {number(before['conversions'])} conversions from {old[0]} to {old[1]} "
        f"and {number(after['conversions'])} from {new[0]} to {new[1]}.",
    ]
    for edit in edits:
        lines.append(f"At {edit['timestamp_utc']}, {edit['resource_name']} changed from "
                     f"`{edit['old_value']}` to `{edit['new_value']}` ({edit['change_event_id']}).")
        if (edit["old_value"], edit["new_value"]) == ("MANY_PER_CLICK", "ONE_PER_CLICK"):
            lines.append("This can reduce reported conversions when a click leads to multiple conversions, "
                         "even if customer behavior stays the same.")
    urls = [e["change_event_id"] for e in window if e["change_type"] == "FINAL_URL"]
    if urls:
        lines.append(f"Landing page changes also occurred in this period ({', '.join(urls)}).")
    lines.append("To measure the counting effect, recount the same conversion-level records under both rules.")
    return "\n\n".join(lines)


def generate_findings(messages):

    results = collect_results(messages)

    sections = []
    question = next((m.content.lower() for m in reversed(messages) if isinstance(m, HumanMessage)), "")
    history = next((d for n, d in results if n == "change_history"), [])
    if "bid" in question and any(n == "change_history" for n, _ in results):
        edits = [e for e in history if "BID" in e["change_type"]]
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        requested = next((d for d in days if d in question), None)
        if requested:
            edits = [e for e in edits if days[date.fromisoformat(e["timestamp_utc"][:10]).weekday()] == requested]
        if edits:
            sections.append("## Bidding assessment\n\n" + "\n".join(
                f"- **Supported** change in {e['resource_name']} at {e['timestamp_utc']} "
                f"({e['change_event_id']}): {e['old_value']} to {e['new_value']}."
                for e in edits) + "\n\n**Cannot be determined** whether bidding caused the CPA movement. "
                "The comparison does not isolate the edit from other changes.")
        else:
            sections.append("No matching bidding change was recorded in the queried UTC dates. "
                            "Its causal impact cannot be determined.")

    for name, data in results:

        if not isinstance(data, dict):
            continue

        if data.get("status") == "cannot be determined":
            continue

        if name == "compare_ads":

            old = data.get("previous_metrics", {})
            new = data.get("current_metrics", {})
            changes = data.get("percentage_changes", {})

            old_cpa = old.get("cpa")
            new_cpa = new.get("cpa")

            if old_cpa is None or new_cpa is None:
                continue

            direction = (
                "increased" if new_cpa > old_cpa
                else "decreased" if new_cpa < old_cpa
                else "remained unchanged"
            )

            lines = [
                "## Executive summary",
                "",
                f"Search CPA {direction} from "
                f"**{number(old_cpa)}** to "
                f"**{number(new_cpa)}**.",
                "",
                "Relative CPA change: "
                f"**{number(changes.get('cpa'), True)}**.",
                "",
                "| Metric | Relative change |",
                "|---|---:|"
            ]

            for key, label in [
                ("spend", "Advertising spend"),
                ("clicks", "Clicks"),
                ("conversions", "Conversions"),
                ("cpc", "Cost per click"),
                ("conversion_rate_percent", "Conversion rate")
            ]:

                lines.append(
                    f"| {label} | "
                    f"{number(changes.get(key), True)} |"
                )

            lines.extend(["", "Values are rounded for display. Effects reconcile before rounding. "
                          "Campaign, device and keyword breakdowns overlap and must not be added together."])
            sections.append("\n".join(lines))

        elif name == "contributions":

            groups = data.get("groups", [])

            if not groups:
                continue

            dimension = data.get(
                "group_by", "group"
            )

            heading = (
                "Campaign drivers"
                if dimension == "campaign_name"
                else "Device drivers"
            )

            lines = [
                f"## {heading}",
                "",
                "| Group | CPA contribution | Share |",
                "|---|---:|---:|"
            ]

            for group in groups:

                label = str(group["group"]).replace(
                    "|", "\\|"
                )

                lines.append(
                    f"| {label} "
                    f"| {number(group.get('contribution'))} "
                    f"| {number(group.get('contribution_share_percent'), True)} |"
                )

            lines.extend([
                "",
                "- Total CPA change: "
                + number(data.get("total_change")),

                "- Spending effect: "
                + number(data.get("total_spend_effect")),

                "- Conversion effect: "
                + number(data.get("total_conversion_effect")),

                "- Unexplained remainder: "
                + number(data.get("unexplained_remainder"))
            ])

            sections.append("\n".join(lines))

    ads = next((d for n, d in results if n == "compare_ads"), None)
    for name, data in results:
        if not ads or name != "compare_website" or data.get("filters") != {
            "session_source": "google", "session_medium": "cpc", "landing_page": None
        }:
            continue
        if any(ads[k] != data[k] for k in ("previous_period", "current_period")):
            continue
        lines = ["## Conversion cross-check", "",
                 "Search Ads vs GA4 google / cpc. Organic traffic is excluded. "
                 "Google CPC can include other campaigns. Key events and Ads conversions "
                 "can differ in attribution and counting.", ""]
        for period in ("previous", "current"):
            key = period + "_metrics"
            a = ads[key]["conversions"] if ads[key]["row_ids"] else None
            b = data[key]["conversions"]
            gap = a - b if None not in (a, b) else None
            lines.append(f"- {period.title()} Ads minus GA4: {number(a)} - {number(b)} = {number(gap)}")
        lines.append("A discrepancy alone cannot establish a tracking fault.")
        if any(n == "change_history" and any(e["change_type"] == "COUNTING_TYPE" for e in events)
               for n, events in results):
            lines.append("A counting edit overlaps the comparison. Conversion totals may not be comparable.")
        sections.append("\n".join(lines))
        break
    return "\n\n".join(sections)


def generate_hypotheses(messages):

    results = collect_results(messages)

    lines = [
        "## Mathematical hypothesis assessment",
        "",
        "| Hypothesis | Classification | Evidence |",
        "|---|---|---|"
    ]

    found = False

    for name, data in results:

        if name != "contributions":
            continue

        if not isinstance(data, dict):
            continue

        if data.get("status") != "success":
            continue

        spend = data.get("total_spend_effect")
        conversion = data.get("total_conversion_effect")
        total = data.get("total_change")

        if total is None:
            continue

        if spend is None or conversion is None:
            continue

        found = True

        spend_status = (
            "Supported" if spend > 0
            else "Ruled out"
        )

        conversion_status = (
            "Supported" if conversion > 0
            else "Ruled out"
        )

        lines.append(
            "| Spending changes increased CPA "
            f"| {spend_status} "
            f"| Spending effect: {number(spend)} |"
        )

        lines.append(
            "| Conversion changes increased CPA "
            f"| {conversion_status} "
            f"| Conversion effect: {number(conversion)} |"
        )

        break

    if not found:
        return ""

    lines.extend([
        "",
        "These classifications describe mathematical "
        "effects, not independently established "
        "business causes."
    ])

    return "\n".join(lines)


def generate_recommendations(messages):

    results = collect_results(messages)

    recommendations = []

    for name, data in results:

        if name == "change_history":

            events = (
                data if isinstance(data, list)
                else data.get("rows", [])
                if isinstance(data, dict)
                else []
            )

            for event in events:

                change = event.get("change_type")

                if change == "COUNTING_TYPE":

                    recommendations.append(
                        "Audit conversion tracking and compare "
                        "conversion-level records under the old "
                        "and new counting configurations."
                    )

                elif change == "FINAL_URL":

                    recommendations.append(
                        "Investigate the old and new landing "
                        "pages using controlled experiments "
                        "and granular attribution data."
                    )

        elif name == "contributions":

            if not isinstance(data, dict):
                continue

            if data.get("status") != "success":
                continue

            groups = data.get("groups", [])

            if groups and data.get("total_change", 0) > 0:

                largest = max(
                    groups,
                    key=lambda group: group["contribution"]
                )

                if largest["contribution"] > 0:

                    recommendations.append(
                        f"Prioritize investigation of "
                        f"{largest['group']}, which has the "
                        "largest positive contribution in "
                        "this breakdown."
                    )

        elif name == "keyword_analysis":

            if not isinstance(data, dict):
                continue

            if data.get("top_keywords"):

                recommendations.append(
                    "Review the highest-contributing keyword "
                    "groups, their search terms, bidding "
                    "settings and conversion performance."
                )

    recommendations = list(
        dict.fromkeys(recommendations)
    )

    if not recommendations:
        return ""

    return (
        "## Recommended next actions\n\n"
        + "\n".join(
            f"- {item}"
            for item in recommendations
        )
    )
