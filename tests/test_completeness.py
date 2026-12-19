
import json

from langchain_core.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)

from app.agent.planner import build_plan

from app.agent.completeness import (
    check_completeness,
    completeness_instruction,
    completeness_report
)


QUESTION = (
    "Investigate Search CPA, campaigns, devices, "
    "keywords, change history, GA4 and landing pages."
)


DATES = {
    "old_start": "2026-11-23",
    "old_end": "2026-11-29",
    "new_start": "2026-11-30",
    "new_end": "2026-12-06"
}


def add_tool(messages, name, args, data=None):

    call_id = f"call_{len(messages)}"

    messages.append(
        AIMessage(
            content="",
            tool_calls=[{
                "name": name,
                "args": args,
                "id": call_id
            }]
        )
    )

    messages.append(
        ToolMessage(
            content=json.dumps(
                data if data is not None
                else {"status": "success"}
            ),
            tool_call_id=call_id,
            name=name
        )
    )


def complete_messages():

    messages = [
        HumanMessage(content=QUESTION)
    ]

    add_tool(
        messages,
        "compare_ads",
        DATES
    )

    add_tool(
        messages,
        "contributions",
        {
            **DATES,
            "group_by": "campaign_name"
        }
    )

    add_tool(
        messages,
        "contributions",
        {
            **DATES,
            "group_by": "device"
        }
    )

    add_tool(
        messages,
        "keyword_analysis",
        {
            **DATES,
            "top_n": 5
        }
    )

    add_tool(
        messages,
        "change_history",
        {
            "start_date": DATES["old_start"],
            "end_date": DATES["new_end"]
        },
        [{
            "change_type": "FINAL_URL",
            "old_value": "https://example.com/pricing",
            "new_value": "https://example.com/pricing-v2"
        }]
    )

    add_tool(
        messages,
        "compare_website",
        DATES
    )

    for page in ["/pricing", "/pricing-v2"]:

        add_tool(
            messages,
            "compare_website",
            {
                **DATES,
                "landing_page": page
            }
        )

    return messages


def test_empty_investigation():

    messages = [
        HumanMessage(content=QUESTION)
    ]

    report = check_completeness(
        messages,
        build_plan(messages)
    )

    assert not report["complete"]
    assert len(report["missing"]) == 6


def test_complete_investigation():

    messages = complete_messages()

    report = check_completeness(
        messages,
        build_plan(messages)
    )

    assert report["complete"]
    assert len(report["completed"]) == 8


def test_missing_landing_page():

    messages = complete_messages()[:-2]

    report = check_completeness(
        messages,
        build_plan(messages)
    )

    assert not report["complete"]
    assert len(report["missing"]) == 1

    assert (
        report["missing"][0]["label"]
        == "Landing page: /pricing-v2"
    )


def test_device_only():

    messages = [
        HumanMessage(
            content="Focus only on desktop performance"
        )
    ]

    add_tool(
        messages,
        "contributions",
        {
            **DATES,
            "group_by": "device"
        }
    )

    report = check_completeness(
        messages,
        build_plan(messages)
    )

    assert report["complete"]
    assert len(report["required"]) == 1


def test_previous_results_not_reused():

    messages = complete_messages()

    messages.append(
        HumanMessage(content=QUESTION)
    )

    report = check_completeness(
        messages,
        build_plan(messages)
    )

    assert not report["complete"]
    assert len(report["completed"]) == 0


def test_wrong_comparison_dates():

    messages = complete_messages()[:-2]

    add_tool(
        messages,
        "compare_website",
        {
            **DATES,
            "new_end": "2026-12-05",
            "landing_page": "/pricing-v2"
        }
    )

    report = check_completeness(
        messages,
        build_plan(messages)
    )

    assert not report["complete"]
    assert len(report["missing"]) == 1


def test_missing_instruction():

    messages = [
        HumanMessage(content=QUESTION)
    ]

    report = check_completeness(
        messages,
        build_plan(messages)
    )

    instruction = completeness_instruction(report)

    assert "INVESTIGATION INCOMPLETE" in instruction
    assert "keyword_analysis" in instruction
    assert "compare_ads" in instruction


def test_report():

    messages = complete_messages()

    report = check_completeness(
        messages,
        build_plan(messages)
    )

    text = completeness_report(report)

    assert "Required analyses: 8" in text
    assert "Executed analyses: 8" in text
    assert "Missing analyses: 0" in text
