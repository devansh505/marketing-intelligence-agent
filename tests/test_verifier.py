
from copy import deepcopy

from app.agent.verifier import verify_tool_result

from app.tools.calculations import compare_periods

from app.tools.contributions import (
    calculate_contributions
)

from app.tools.ga4_analysis import compare_ga4

from app.tools.keyword_analysis import analyze_keywords


CLIENT = "globex"

ARGS = {
    "old_start": "2026-11-23",
    "old_end": "2026-11-29",
    "new_start": "2026-11-30",
    "new_end": "2026-12-06"
}


def test_correct_ads():

    data = compare_periods(
        CLIENT, CLIENT, **ARGS
    )

    result = verify_tool_result(
        CLIENT, "compare_ads", ARGS, data
    )

    assert result["status"] == "passed", result


def test_incorrect_cpa():

    data = compare_periods(
        CLIENT, CLIENT, **ARGS
    )

    wrong = deepcopy(data)

    wrong["current_metrics"]["cpa"] = 100

    result = verify_tool_result(
        CLIENT, "compare_ads", ARGS, wrong
    )

    print("Caught incorrect CPA:", result)

    assert result["status"] == "failed"


def test_device_contributions():

    args = {
        **ARGS,
        "group_by": "device"
    }

    data = calculate_contributions(
        CLIENT, CLIENT, **args
    )

    result = verify_tool_result(
        CLIENT, "contributions", args, data
    )

    assert result["status"] == "passed", result


def test_incorrect_contribution():

    args = {
        **ARGS,
        "group_by": "device"
    }

    data = calculate_contributions(
        CLIENT, CLIENT, **args
    )

    data["groups"][0]["contribution"] = 999

    result = verify_tool_result(
        CLIENT, "contributions", args, data
    )

    print("Caught incorrect contribution:", result)

    assert result["status"] == "failed"


def test_ga4_missing_data():

    args = {
        **ARGS,
        "landing_page": "/pricing-v2"
    }

    data = compare_ga4(
        CLIENT, CLIENT, **args
    )

    result = verify_tool_result(
        CLIENT, "compare_website", args, data
    )

    assert result["status"] == "passed", result


def test_false_zero():

    args = {
        **ARGS,
        "landing_page": "/pricing-v2"
    }

    data = compare_ga4(
        CLIENT, CLIENT, **args
    )

    data["previous_metrics"]["sessions"] = 0

    result = verify_tool_result(
        CLIENT, "compare_website", args, data
    )

    print("Caught false zero:", result)

    assert result["status"] == "failed"


def test_keyword_analysis():

    args = {
        **ARGS,
        "top_n": 5
    }

    data = analyze_keywords(
        CLIENT, CLIENT, **args
    )

    result = verify_tool_result(
        CLIENT, "keyword_analysis", args, data
    )

    assert result["status"] == "passed", result


def test_wrong_keyword_total():

    args = {
        **ARGS,
        "top_n": 5
    }

    data = analyze_keywords(
        CLIENT, CLIENT, **args
    )

    data["top_keywords_contribution"] = 16.20

    result = verify_tool_result(
        CLIENT, "keyword_analysis", args, data
    )

    print("Caught wrong keyword total:", result)

    assert result["status"] == "failed"
