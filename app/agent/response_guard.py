
from app.agent.verifier import verify_messages


def guard_response(client, messages):

    verification = verify_messages(client, messages)

    results = verification["results"]

    unchecked = [
        item for item in results
        if item["status"] not in {
            "passed", "insufficient_data"
        }
    ]

    from app.agent.planner import build_plan
    from app.agent.completeness import check_completeness
    plan = build_plan(messages, client)
    coverage = check_completeness(messages, plan)
    allowed = (
        coverage["complete"] and not plan.get("invalid_dates")
        and bool(results)
        and verification["status"] != "failed"
        and not unchecked
    )

    return {
        "allowed": allowed,
        "message": None if allowed else (
            "The investigation did not complete "
            "independent verification. "
            "Unverified analytical results "
            "have been withheld."
        ),
        "verification": verification
    }


def verification_report(result):

    verification = result["verification"]
    results = verification["results"]

    labels = {
        "passed": "PASSED",
        "failed": "FAILED",
        "not_checked": "NOT CHECKED",
        "insufficient_data": "INSUFFICIENT DATA"
    }

    lines = [
        "",
        "---",
        "",
        "### Independent tool verification",
        "",
        "| Tool | Verification status |",
        "|---|---|"
    ]

    for item in results:

        status = labels.get(
            item["status"],
            item["status"]
        )

        lines.append(
            f"| {item['tool']} | {status} |"
        )

    passed = sum(
        item["status"] == "passed"
        for item in results
    )

    failed = sum(
        item["status"] == "failed"
        for item in results
    )

    unchecked = sum(
        item["status"] == "not_checked"
        for item in results
    )

    insufficient = sum(
        item["status"] == "insufficient_data"
        for item in results
    )

    lines.extend([
        "",
        f"- Total checks: {len(results)}",
        f"- Passed checks: {passed}",
        f"- Failed checks: {failed}",
        f"- Not checked: {unchecked}",
        f"- Insufficient data: {insufficient}"
    ])

    if not result["allowed"]:

        lines.extend([
            "",
            "**Unverified analytical results withheld.**"
        ])

    lines.extend([
        "",
        "Verification checks structured tool results "
        "against the underlying dataset. "
        "It does not establish business causation. "
        "Insufficient data is not a successful "
        "numerical verification."
    ])

    return "\n".join(lines)
