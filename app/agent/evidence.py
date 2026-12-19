
import json

from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    ToolMessage
)


SOURCES = {
    "campaign_metrics": "ads_campaign_daily.json",
    "keyword_metrics": "ads_keyword_daily.json",
    "change_history": "ads_change_history.json",
    "ga4_traffic": "ga4_source_medium.json",
    "landing_pages": "ga4_landing_page.json",
    "compare_ads": "ads_campaign_daily.json",
    "contributions": "ads_campaign_daily.json",
    "keyword_analysis": "ads_keyword_daily.json"
}


def collect_ids(data):

    ids = set()

    if isinstance(data, dict):

        for key, value in data.items():

            if key in {
                "row_id",
                "event_id",
                "change_event_id"
            }:

                if isinstance(value, (str, int)):
                    ids.add(str(value))

            elif key in {
                "row_ids",
                "event_ids",
                "change_event_ids"
            }:

                if isinstance(value, list):
                    ids.update(
                        str(item) for item in value
                    )

            else:
                ids.update(collect_ids(value))

    elif isinstance(data, list):

        for item in data:
            ids.update(collect_ids(item))

    return ids


def number(value):

    if value is None:
        return "N/A"

    if abs(value) < 1e-9:
        value = 0

    return f"{value:,.2f}"


def contribution_table(data):

    groups = data.get("groups", [])

    if not groups:
        return []

    lines = [
        "### Verified CPA contribution breakdown",
        "",
        "| Group | Previous CPA | Current CPA | Spend effect | Conversion effect | Contribution | Share |",
        "|---|---:|---:|---:|---:|---:|---:|"
    ]

    for group in groups:

        before = group["previous"]
        after = group["current"]

        share = group.get(
            "contribution_share_percent"
        )

        share_text = (
            f"{number(share)}%"
            if share is not None
            else "N/A"
        )

        lines.append(
            f"| {group['group']} "
            f"| {number(before['cpa'])} "
            f"| {number(after['cpa'])} "
            f"| {number(group['spend_effect'])} "
            f"| {number(group['conversion_effect'])} "
            f"| {number(group['contribution'])} "
            f"| {share_text} |"
        )

    lines.extend([
        "",
        f"- Total CPA change: {number(data.get('total_change'))}",
        f"- Explained change: {number(data.get('explained_change'))}",
        f"- Unexplained remainder: {number(data.get('unexplained_remainder'))}"
    ])

    verification = data.get("verification", {})

    if verification.get("passed") is True:

        lines.append(
            "- Mathematical reconciliation: PASSED"
        )

    elif verification.get("passed") is False:

        lines.append(
            "- Mathematical reconciliation: FAILED"
        )

    lines.extend([
        "",
        "These are mathematical contributions, not proof of business causation.",
        ""
    ])

    return lines


def change_history_table(data):

    if isinstance(data, dict):
        rows = data.get("rows", [])

    elif isinstance(data, list):
        rows = data

    else:
        return []

    if not rows:
        return []

    lines = [
        "### Recorded configuration changes",
        "",
        "| Event ID | Timestamp UTC | Resource | Change | Previous value | New value |",
        "|---|---|---|---|---|---|"
    ]

    def clean(value):

        return str(value).replace(
            "|", "\\|"
        ).replace("\n", " ")

    for row in rows:

        lines.append(
            f"| {clean(row.get('change_event_id', 'N/A'))} "
            f"| {clean(row.get('timestamp_utc', 'N/A'))} "
            f"| {clean(row.get('resource_name', 'N/A'))} "
            f"| {clean(row.get('change_type', 'N/A'))} "
            f"| {clean(row.get('old_value', 'N/A'))} "
            f"| {clean(row.get('new_value', 'N/A'))} |"
        )

    lines.extend([
        "",
        "These events confirm that settings changed. Their individual causal impact cannot be established from change history alone.",
        ""
    ])

    return lines


def build_evidence(messages):

    calls = {}
    sections = []
    tables = []
    seen = set()
    source_registry = {}

    # Restrict evidence to the current user turn.
    start = 0

    for index, message in enumerate(messages):

        if isinstance(message, HumanMessage):
            start = index

    messages = messages[start:]

    for message in messages:

        if isinstance(message, AIMessage):

            for call in message.tool_calls:
                calls[call["id"]] = call

        elif isinstance(message, ToolMessage):

            if getattr(message, "status", None) == "error":
                continue

            call = calls.get(
                message.tool_call_id, {}
            )

            name = call.get(
                "name", message.name
            )

            args = call.get("args", {})

            try:

                data = (
                    json.loads(message.content)
                    if isinstance(message.content, str)
                    else message.content
                )

            except (ValueError, TypeError):
                continue

            if isinstance(data, dict):

                source = data.get(
                    "source",
                    SOURCES.get(name)
                )

                formulas = data.get(
                    "formulas", {}
                )

            else:

                source = SOURCES.get(name)
                formulas = {}

            if name == "compare_website" and not source:

                source = (
                    "ga4_landing_page.json"
                    if args.get("landing_page")
                    else "ga4_source_medium.json"
                )

            if not source:
                continue

            ids = sorted(collect_ids(data))

            signature = (
                name,
                json.dumps(args, sort_keys=True),
                source,
                tuple(ids)
            )

            if signature in seen:
                continue

            seen.add(signature)

            evidence_number = len(sections) + 1

            lines = [
                f"#### Evidence {evidence_number}",
                "",
                f"- **Tool:** `{name}`",
                f"- **Source:** `{source}`",
                "- **Executed parameters:**",
                "",
                "```json",
                json.dumps(args, indent=2),
                "```",
                ""
            ]

            if isinstance(data, dict):

                filters = data.get(
                    "filters",
                    data.get("filter")
                )

                if filters:

                    lines.extend([
                        "**Applied filters:**",
                        "",
                        "```json",
                        json.dumps(filters, indent=2),
                        "```",
                        ""
                    ])

                if data.get("status") == "cannot be determined":

                    lines.append(
                        f"**Limitation:** {data.get('reason', 'Insufficient data')}"
                    )

            lines.extend(["**Reproduce with the authenticated client and parameters above:**", "",
                          "~~~python", "from app.agent.tools import build_tools",
                          f"next(t for t in build_tools(client) if t.name == {name!r}).invoke({args!r})",
                          "~~~", ""])
            if name == "grouped_metrics":
                for group in data["groups"]:
                    lines.append("- " + " / ".join(map(str, group["key"])) + ": "
                                 + ", ".join(group["metrics"]["row_ids"]))
                if data["denominator"]:
                    lines.append("- Denominator: " + ", ".join(data["denominator"]["row_ids"]))
            if formulas:

                lines.append(
                    "**Calculation formulas:**"
                )

                lines.append("")

                for key, formula in formulas.items():

                    lines.append(
                        f"- `{key}` = `{formula}`"
                    )

                lines.append("")

            if name == "contributions" and isinstance(data, dict):

                tables.extend(
                    contribution_table(data)
                )

                for group in data.get("groups", []):

                    lines.extend([
                        "",
                        f"**Group: {group['group']}**",
                        "",
                        "**Previous period IDs:**",
                        "",
                        ", ".join(
                            group["previous"]["row_ids"]
                        ) or "No matching records.",
                        "",
                        "**Current period IDs:**",
                        "",
                        ", ".join(
                            group["current"]["row_ids"]
                        ) or "No matching records."
                    ])

            if name == "change_history":

                tables.extend(
                    change_history_table(data)
                )

            if isinstance(data, dict):

                comparison_source = data.get(
                    "comparison_source"
                )

                if comparison_source:

                    lines.append(
                        f"**Additional source:** `{comparison_source}`"
                    )

            registry_key = (
                source,
                tuple(ids)
            )

            lines.extend([
                "",
                f"**Exact source IDs ({len(ids)}):**",
                ""
            ])

            if not ids:

                lines.append(
                    "No source IDs returned by this tool."
                )

            elif registry_key in source_registry:

                lines.append(
                    f"Same combined source IDs as Evidence {source_registry[registry_key]}."
                )

            else:

                lines.append(", ".join(ids))

                source_registry[
                    registry_key
                ] = evidence_number

            sections.append(
                "\n".join(lines)
            )

    if not sections:
        return ""

    output = ["", "", "---", ""]

    if tables:

        output.extend(tables)

        output.extend([
            "",
            "---",
            ""
        ])

    output.append(
        "### Executed analysis and source evidence"
    )

    output.append("")

    output.extend(
        "\n\n".join(sections).split("\n")
    )

    return "\n".join(output)
