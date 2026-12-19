
import json

from langchain_core.messages import (
    HumanMessage,
    ToolMessage
)


def number(value, percent=False):

    if value is None:
        return "N/A"

    if abs(value) < 1e-9:
        value = 0

    result = f"{value:,.2f}"

    if percent:
        result += "%"

    return result


def clean(value):

    return str(value).replace(
        "|", "\\|"
    ).replace("\n", " ")


def period_text(period):

    if not period or len(period) != 2:
        return "Unavailable"

    return f"{period[0]} to {period[1]}"


def comparison_table(data, heading, fields):

    previous = data.get("previous_metrics", {})
    current = data.get("current_metrics", {})
    changes = data.get("percentage_changes", {})
    if previous.get("row_ids") == []:
        previous = {}
    if current.get("row_ids") == []:
        current = {}
    if not previous or not current:
        changes = {}

    lines = [
        f"## {heading}",
        "",
        f"**Previous period:** "
        f"{period_text(data.get('previous_period'))}",
        "",
        f"**Current period:** "
        f"{period_text(data.get('current_period'))}",
        "",
        "| Metric | Previous | Current | Change |",
        "|---|---:|---:|---:|"
    ]

    for key, label in fields:

        percent = key.endswith("_percent")

        lines.append(
            f"| {label} "
            f"| {number(previous.get(key), percent)} "
            f"| {number(current.get(key), percent)} "
            f"| {number(changes.get(key), True)} |"
        )

    lines.append("")

    for warning in data.get("warnings", []):

        lines.append(f"- {clean(warning)}")

    return "\n".join(lines)


ADS_FIELDS = [
    ("spend", "Spend"),
    ("impressions", "Impressions"),
    ("clicks", "Clicks"),
    ("conversions", "Conversions"),
    ("cpa", "CPA"),
    ("cpc", "CPC"),
    ("ctr_percent", "CTR"),
    ("conversion_rate_percent", "Conversion rate"),
    ("roas", "ROAS")
]


GA4_FIELDS = [
    ("sessions", "Sessions"),
    ("engaged_sessions", "Engaged sessions"),
    ("engagement_rate_percent", "Engagement rate"),
    ("conversions", "Key event conversions"),
    ("conversion_rate_percent", "Key events per 100 sessions"),
    ("revenue", "Revenue"),
    ("revenue_per_session", "Revenue per session")
]


def campaign_table(data):

    metrics = data.get("metrics", {})

    lines = [
        "## Google Ads performance",
        "",
        f"**Period:** {data.get('start_date')} "
        f"to {data.get('end_date')}",
        "",
        "| Metric | Value |",
        "|---|---:|"
    ]

    if not data.get("row_count"):

        return (
            "## Google Ads performance\n\n"
            "No matching records were found."
        )

    for key, label in ADS_FIELDS:

        lines.append(
            f"| {label} | "
            f"{number(metrics.get(key), key.endswith('_percent'))} |"
        )

    return "\n".join(lines)


def keyword_table(data):

    if data.get("status") == "cannot be determined":

        return (
            "## Keyword analysis\n\n"
            + clean(data.get("reason"))
        )

    groups = data.get("top_keywords", [])

    lines = [
        f"## Top {len(groups)} keyword groups",
        "",
        f"**Previous period:** "
        f"{period_text(data.get('previous_period'))}",
        "",
        f"**Current period:** "
        f"{period_text(data.get('current_period'))}",
        "",
        "| Keyword | Campaign | Device | "
        "Previous CPA | Current CPA | Contribution |",
        "|---|---|---|---:|---:|---:|"
    ]

    for group in groups:

        previous = group.get("previous", {})
        current = group.get("current", {})

        lines.append(
            f"| {clean(group.get('keyword'))} "
            f"| {clean(group.get('campaign'))} "
            f"| {clean(group.get('device'))} "
            f"| {number(previous.get('cpa'))} "
            f"| {number(current.get('cpa'))} "
            f"| {number(group.get('contribution'))} |"
        )

    lines.extend([
        "",
        "- Total keyword CPA change: "
        + number(data.get("keyword_cpa_change")),

        "- Top keyword groups' contribution: "
        + number(data.get("top_keywords_contribution")),

        "- Remaining keyword groups' contribution: "
        + number(data.get("remaining_keywords_contribution")),

        "- Unexplained remainder: "
        + number(data.get("unexplained_remainder"))
    ])

    if data.get("keyword_coverage_matches_search"):

        lines.append(
            "- Keyword coverage matches Search totals."
        )

    else:

        lines.append(
            "- Keyword coverage does not establish "
            "complete reconciliation with Search totals."
        )

    lines.append(
        "\nKeyword contributions are mathematical "
        "effects, not proof of business causation."
    )

    return "\n".join(lines)


def grouped_table(data):
    dimension = data["dimension"]
    web = dimension in ("source_medium", "landing_page")
    title = {"search": "Campaign type", "landing_page": "Landing page / source / medium", "source_medium": "Source / medium",
             "campaign": "Campaign ID / name", "keyword": "Campaign ID / ad group / keyword / match type",
             "device": "Device"}[dimension]
    fields = ["sessions", "conversions", "revenue"] if web else [
        "spend", "clicks", "impressions", "conversions", "cpa"]
    share = data["share"]
    if share:
        fields = [share, "share_percent"]
    lines = [f"## {title} ({period_text(data['period'])})", ""]
    if data["filters"]:
        lines.extend([", ".join(f"{k} = {clean(v)}" for k, v in data["filters"].items()), ""])
    if not data["groups"]:
        return "\n".join(lines + ["No matching records. Performance cannot be determined."])
    if share:
        total = data["denominator"][share]
        lines.extend([f"Total {share} across matching devices: **{number(total)}**.", ""])
        if not total:
            lines.extend(["Share is unavailable because the denominator is zero.", ""])
    labels = {"cpa": "CPA", "share_percent": f"{share.title()} share" if share else ""}
    lines.extend(["| " + title + " | " + " | ".join(labels.get(k, k.title()) for k in fields) + " |",
                  "|---|" + "---:|" * len(fields)])
    for group in data["groups"]:
        key = " / ".join(map(clean, group["key"]))
        values = [number(group["metrics"][k], k == "share_percent") for k in fields]
        lines.append(f"| {key} | " + " | ".join(values) + " |")
    return "\n".join(lines)


def website_table(data):

    filters = data.get("filters", {})

    source = filters.get("session_source", "N/A")
    medium = filters.get("session_medium", "N/A")
    page = filters.get("landing_page")

    heading = f"GA4: {source} / {medium}"

    if page:
        heading += f" — {page}"

    return comparison_table(
        data,
        heading,
        GA4_FIELDS
    )


def cause_table(events):

    lines = [
        "## Configuration change assessment",
        "",
        "| Recorded change | Event ID | Causal impact |",
        "|---|---|---|"
    ]

    found = False

    for event in events:

        change = event.get("change_type")

        if not change:
            continue

        found = True

        lines.append(
            f"| {clean(change)} "
            f"| {clean(event.get('change_event_id'))} "
            "| Cannot be determined |"
        )

    if not found:
        return ""

    lines.extend([
        "",
        "The configuration changes are confirmed "
        "by the recorded events.",
        "",
        "Their individual causal impact on CPA "
        "cannot be established from change history "
        "and aggregate performance data alone.",
        "",
        "Additional evidence required:",
        "",
        "- Compare affected campaigns with unaffected controls and check overlapping edits.",
        "- Conversion-level tracking records and "
        "counting configuration audits.",
        "- Landing page experiments or granular "
        "attribution evidence."
    ])

    return "\n".join(lines)


def render_response(messages):

    start = 0

    for index, message in enumerate(messages):

        if isinstance(message, HumanMessage):

            start = index

    sections = []
    events = []
    seen = set()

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

        name = message.name

        signature = (
            name,
            json.dumps(data, sort_keys=True)
        )

        if signature in seen:
            continue

        seen.add(signature)

        if name == "change_history":

            if isinstance(data, list):
                events.extend(data)
                if not data:
                    sections.append("No account changes were recorded in the requested period.")

            elif isinstance(data, dict):
                events.extend(data.get("rows", []))

            continue

        if not isinstance(data, dict):
            continue

        if name == "grouped_metrics":
            sections.append(grouped_table(data))
        elif name == "campaign_metrics":

            sections.append(campaign_table(data))

        elif name == "compare_ads":

            sections.append(
                comparison_table(
                    data,
                    "Search performance comparison",
                    ADS_FIELDS
                )
            )

        elif name == "keyword_analysis":

            sections.append(keyword_table(data))

        elif name == "compare_website":

            sections.append(website_table(data))

    assessment = cause_table(events)

    if assessment:
        sections.append(assessment)

    return "\n\n".join(sections)
