
from app.agent.findings import collect_results

from app.agent.renderer import (
    number,
    period_text,
    comparison_table,
    ADS_FIELDS
)


def render_device_response(messages, plan):

    device = plan["device"]

    for name, data in collect_results(messages):

        if name != "contributions":
            continue

        if not isinstance(data, dict):
            continue

        if data.get("group_by") != "device":
            continue

        if data.get("status") != "success":
            continue

        for group in data.get("groups", []):

            if group["group"] != device:
                continue

            previous = group["previous"]
            current = group["current"]

            comparison = {
                "previous_period": data["previous_period"],
                "current_period": data["current_period"],
                "previous_metrics": previous,
                "current_metrics": current,
                "percentage_changes": group["percentage_changes"]
            }

            lines = [
                f"## {device.title()} performance",
                "",
                f"CPA changed from "
                f"**{number(previous.get('cpa'))}** to "
                f"**{number(current.get('cpa'))}**.",
                "",
                comparison_table(
                    comparison,
                    "Performance comparison",
                    ADS_FIELDS
                ),
                "",
                "## Contribution to overall Search CPA",
                "",
                "| Metric | Value |",
                "|---|---:|",
                f"| Overall CPA change | "
                f"{number(data.get('total_change'))} |",
                f"| {device} contribution | "
                f"{number(group.get('contribution'))} |",
                f"| Contribution share | "
                f"{number(group.get('contribution_share_percent'), True)} |",
                f"| Spending effect | "
                f"{number(group.get('spend_effect'))} |",
                f"| Conversion effect | "
                f"{number(group.get('conversion_effect'))} |",
                "",
                "## Mathematical hypothesis assessment",
                "",
                "| Hypothesis | Classification |",
                "|---|---|"
            ]

            for key, label in [
                ("spend_effect", "Spending increased CPA"),
                ("conversion_effect", "Conversion changes increased CPA")
            ]:

                value = group.get(key)

                status = (
                    "Cannot be determined"
                    if value is None
                    else "Supported"
                    if value > 0
                    else "Ruled out"
                )

                lines.append(
                    f"| {label} | {status} |"
                )

            lines.extend([
                "",
                "These contributions explain mathematical "
                "effects, not confirmed business causes.",
                "",
                "## Source evidence",
                "",
                "- Tool: contributions",
                "- Source: ads_campaign_daily.json",
                "- Campaign type: SEARCH",
                f"- Device: {device}",
                "- Group by: device",
                "",
                "**Previous period row IDs:**",
                "",
                ", ".join(previous.get("row_ids", [])),
                "",
                "**Current period row IDs:**",
                "",
                ", ".join(current.get("row_ids", [])),
                "",
                "**Overall Search comparison row IDs:**",
                "",
                ", ".join(
                    data.get("previous_metrics", {}).get("row_ids", [])
                    + data.get("current_metrics", {}).get("row_ids", [])
                ),
                "",
                "**Calculation formulas:**",
                ""
            ])

            for key, formula in data.get("formulas", {}).items():

                lines.append(
                    f"- `{key}` = `{formula}`"
                )

            from app.agent.completeness import get_executed_tools
            for tool in get_executed_tools(messages):
                if tool["name"] == name:
                    lines.extend(["", "### Executed analysis and source evidence", "",
                                  "~~~python", "from app.agent.tools import build_tools",
                                  f"next(t for t in build_tools(client) if t.name == {name!r}).invoke({tool['args']!r})",
                                  "~~~"])
            return "\n".join(lines)

    return (
        f"Cannot determine {device.lower()} performance "
        "from the available verified results."
    )
