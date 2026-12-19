
import json
import re

from urllib.parse import urlparse

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)


def current_turn(messages):

    for index in range(len(messages) - 1, -1, -1):

        if isinstance(messages[index], HumanMessage):

            return messages[index:]

    return []


def latest_analysis(messages):
    """Keep context through the latest tool-backed turn, skipping chat-only turns."""
    while messages:
        turn = current_turn(messages)
        if not turn:
            break
        if get_executed_tools(turn):
            return messages
        messages = messages[:-len(turn)]
    return []


def get_executed_tools(messages):

    calls = {}
    results = []

    for message in current_turn(messages):

        if isinstance(message, AIMessage):

            for call in message.tool_calls:

                calls[call["id"]] = call

        elif isinstance(message, ToolMessage):

            if getattr(message, "status", None) == "error":
                continue

            call = calls.get(message.tool_call_id)

            if not call:
                continue

            try:

                data = (
                    json.loads(message.content)
                    if isinstance(message.content, str)
                    else message.content
                )

            except (ValueError, TypeError):
                continue

            if not isinstance(data, (dict, list)):
                continue

            results.append({
                "name": call["name"],
                "args": call.get("args", {}),
                "data": data
            })

    return results


def is_comprehensive(question):

    text = question.lower()

    topics = [
        "campaign",
        "device",
        "keyword",
        "change history",
        "landing page",
        "ga4",
        "google cpc"
    ]

    count = sum(
        topic in text for topic in topics
    )

    explicit = any(
        phrase in text
        for phrase in [
            "complete investigation",
            "comprehensive investigation",
            "full investigation",
            "investigate everything"
        ]
    )

    return explicit or count >= 5


def extract_landing_pages(results):

    pages = set()

    for result in results:

        if result["name"] != "change_history":
            continue

        data = result["data"]

        if not isinstance(data, list):
            continue

        for event in data:

            if not isinstance(event, dict):
                continue

            if event.get("change_type") != "FINAL_URL":
                continue

            for field in ["old_value", "new_value"]:

                value = event.get(field)

                if not isinstance(value, str):
                    continue

                parsed = urlparse(value)

                if parsed.scheme in {"http", "https"}:
                    pages.add(parsed.path or "/")

                elif value.startswith("/"):
                    pages.add(parsed.path or "/")

    return sorted(pages)


def matches(result, name, filters):

    if result["name"] != name:
        return False

    args = result["args"]

    defaults = {
        "group_by": "campaign_name",
        "source": "google",
        "medium": "cpc",
        "landing_page": None,
        "top_n": 5
    }

    for key, value in filters.items():

        actual = args.get(
            key,
            defaults.get(key)
        )

        if actual != value:
            return False

    return True


def comparison_dates(results):

    fields = [
        "old_start",
        "old_end",
        "new_start",
        "new_end"
    ]

    preferred = sorted(
        results,
        key=lambda item: item["name"] != "compare_ads"
    )

    for result in preferred:

        args = result["args"]

        if all(field in args for field in fields):

            return {
                field: args[field]
                for field in fields
            }

    return {}


def check_completeness(messages, plan):

    turn = current_turn(messages)

    question = (
        str(turn[0].content)
        if turn else ""
    )

    results = get_executed_tools(messages)

    required = []

    ranges = plan.get("ranges", [])
    dates = comparison_dates(results)
    if len(ranges) == 2:
        dates = dict(old_start=ranges[0][0], old_end=ranges[0][1],
                     new_start=ranges[1][0], new_end=ranges[1][1])

    def require(label, name, filters=None):

        required.append({
            "label": label,
            "name": name,
            "filters": filters or {}
        })

    if plan.get("scope") in {"grouped", "history"}:
        for period in ranges or [None]:
            args = dict(plan.get("group_args", {}))
            if period:
                args.update(start_date=period[0], end_date=period[1])
            require(args.get("dimension", "Change history"), plan["allowed_tools"][0], args)

    elif plan.get("scope") == "comparison":
        require("Search performance", "compare_ads", dates)
        for group in plan.get("breakdowns", []):
            label = "Campaign" if group == "campaign_name" else "Device"
            require(f"{label} contributions", "contributions", {**dates, "group_by": group})
    elif plan.get("scope") == "device":

        require(
            "Device contributions",
            "contributions",
            {
                **dates,
                "group_by": "device"
            }
        )

    elif plan.get("scope") == "investigation" or is_comprehensive(question):

        require(
            "Overall Search comparison",
            "compare_ads",
            dates
        )

        require(
            "Campaign contributions",
            "contributions",
            {
                **dates,
                "group_by": "campaign_name"
            }
        )

        require(
            "Device contributions",
            "contributions",
            {
                **dates,
                "group_by": "device"
            }
        )

        match = re.search(
            r"\btop\s+(\d+)\b",
            question.lower()
        )

        top_n = (
            max(1, min(int(match.group(1)), 20))
            if match else 5
        )

        require(
            "Keyword contribution analysis",
            "keyword_analysis",
            {
                **dates,
                "top_n": top_n
            }
        )

        history_dates = {}

        if dates:

            history_dates = {
                "start_date": min(
                    dates["old_start"],
                    dates["new_start"]
                ),
                "end_date": max(
                    dates["old_end"],
                    dates["new_end"]
                )
            }

        require(
            "Configuration change history",
            "change_history",
            history_dates
        )

        require(
            "Overall Google CPC traffic",
            "compare_website",
            {
                **dates,
                "source": "google",
                "medium": "cpc",
                "landing_page": None
            }
        )

        for page in extract_landing_pages(results):

            require(
                f"Landing page: {page}",
                "compare_website",
                {
                    **dates,
                    "source": "google",
                    "medium": "cpc",
                    "landing_page": page
                }
            )

    if not required and not results:
        require("Relevant analytical evidence", "analysis")

    completed = []
    missing = []

    for item in required:

        found = any(
            matches(
                result,
                item["name"],
                item["filters"]
            )
            for result in results
        )

        if found:
            completed.append(item)

        else:
            missing.append(item)

    if plan.get("allowed_tools") and any(
        not any(matches(result, item["name"], item["filters"]) for item in required)
        for result in results
    ):
        missing.append({"label": "Unexpected analysis", "name": "scope", "filters": {}})
    return {
        "complete": not missing,
        "required": required,
        "completed": completed,
        "missing": missing
    }


def completeness_instruction(report):

    if report["complete"]:
        return ""

    lines = [
        "INVESTIGATION INCOMPLETE.",
        "Execute the following missing analyses",
        "before producing a final answer:"
    ]

    for item in report["missing"]:

        lines.append(
            f"- {item['label']}: "
            f"{item['name']} "
            f"{json.dumps(item['filters'])}"
        )

    lines.append(
        "Preserve the comparison dates. "
        "Do not repeat completed analyses."
    )

    return "\n".join(lines)


def completeness_report(report):

    if not report["required"]:
        return ""

    lines = [
        "### Investigation completeness",
        "",
        "| Required analysis | Status |",
        "|---|---|"
    ]

    for item in report["completed"]:

        lines.append(
            f"| {item['label']} | EXECUTED |"
        )

    for item in report["missing"]:

        lines.append(
            f"| {item['label']} | MISSING |"
        )

    lines.extend([
        "",
        f"Required analyses: {len(report['required'])}",
        f"Executed analyses: {len(report['completed'])}",
        f"Missing analyses: {len(report['missing'])}",
        "",
        "Execution completeness does not establish "
        "numerical accuracy or business causation."
    ])

    return "\n".join(lines)
