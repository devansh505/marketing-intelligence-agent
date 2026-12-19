
import re

from langchain_core.messages import HumanMessage


def get_latest_question(messages):

    for message in reversed(messages):

        if isinstance(message, HumanMessage):
            return str(message.content).strip()

    return ""


def named_dates(text, end):
    """Resolve named month ranges against the fixture year when omitted."""
    from datetime import date
    from calendar import month_abbr

    months = {name.lower(): n for n, name in enumerate(month_abbr) if name}
    month = r"(?:" + "|".join(months) + r")[a-z]*"
    matches = re.findall(
        rf"\b({month})\s+(\d{{1,2}})\b(?:,?\s+(\d{{4}}))?"
        rf"(?:\s*(?:-|to|through)\s*(?:({month})\s+)?(\d{{1,2}})\b(?:,?\s+(\d{{4}}))?)?",
        text,
    )
    dates = []
    for first, day, year, last, final_day, final_year in matches:
        m = months[first[:3]]
        n = months[last[:3]] if last else m
        y = int(final_year or year or end[:4])
        dates.append(date(int(year) if year else y - (m > n), m, int(day)).isoformat())
        if final_day:
            dates.append(date(y, n, int(final_day)).isoformat())
    return dates


def periods(messages, client, compare):
    from datetime import date, timedelta
    from app.data.date_context import get_date_context
    from app.agent.completeness import get_executed_tools, current_turn

    context = get_date_context(client)
    text = get_latest_question(messages).lower()
    dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", text)
    start, end = context["new_start"], context["new_end"]
    dates = dates or named_dates(text, end)
    previous = None
    rolling = re.search(r"\b(?:last|past) (\d+) days?\b", text)
    if len(dates) == 4:
        compare = True
    if rolling:
        end = context["data_end"]
        days = int(rolling[1])
        if not 1 <= days <= (date.fromisoformat(end) - date.fromisoformat(context["data_start"])).days + 1:
            raise ValueError
        start = (date.fromisoformat(end) - timedelta(days=days - 1)).isoformat()
    elif dates:
        if len(dates) == 4:
            previous = dates[:2]
        elif len(dates) not in (1, 2):
            raise ValueError
        start, end = dates[-2] if len(dates) > 1 else dates[0], dates[-1]
    elif re.search(r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d|"
                   r"\b(today|yesterday|month|quarter|year|weeks)\b|\d+/\d+", text):
        raise ValueError
    elif re.search(r"\b(previous week|week before)\b", text) and not compare:
        start, end = context["old_start"], context["old_end"]
    elif not re.search(r"\b(last|this|latest|past) week\b", text):
        prior = messages[:-len(current_turn(messages))]
        while prior:
            tools = get_executed_tools(prior)
            if tools:
                args = tools[0]["args"]
                if "new_start" in args:
                    start, end = args["new_start"], args["new_end"]
                    previous = [args["old_start"], args["old_end"]]
                else:
                    start, end = args["start_date"], args["end_date"]
                    if len(tools) == 2 and all(t["name"] == "grouped_metrics" for t in tools):
                        previous = [start, end]
                        start, end = tools[-1]["data"]["period"]
                break
            prior = prior[:-len(current_turn(prior))]
    ranges = [[start, end]]
    if compare:
        last = date.fromisoformat(start) - timedelta(days=1)
        first = last - (date.fromisoformat(end) - date.fromisoformat(start))
        ranges.insert(0, previous or [first.isoformat(), last.isoformat()])
    if any(not context["data_start"] <= a <= b <= context["data_end"] for a, b in ranges):
        raise ValueError
    if compare and ranges[0] == ranges[1]:
        raise ValueError
    for a, b in ranges:
        date.fromisoformat(a)
        date.fromisoformat(b)
    return ranges


def build_plan(messages, client=None):

    question = get_latest_question(messages)
    text = question.lower()

    plan = {
        "scope": "general",
        "device": None,
        "allowed_tools": None
    }

    def has(pattern):
        return bool(re.search(pattern, text))

    device = re.search(r"\b(desktop|mobile|tablet)\b", text)
    device = device[0].upper() if device else None
    share = has(r"percent|%|share|proportion|fraction|how much of|portion of") and not has(r"impression share|percent(?:age)? change|cpa (?:change|increase|decrease|contribution)")
    focused = has(r"\b(only|focus|specifically)\b")
    compare = has(r"\b(compar\w*|versus|vs|against|previous period|week.over.week|change in)\b") or len(re.findall(r"\d{4}-\d\d-\d\d", text)) == 4
    cpa = has(r"\bcpa\b|cost per (?:conversion|acquisition)")
    investigation = has(r"full investigation|comprehensive investigation|investigate everything") or (
        cpa and has(r"why|what happened|rose|increas|decreas|jump|spik|driver|explain|investigat|cause|impact|sharply"))
    web = has(r"landing[ -]?pages?|ga4|source[/ ]|medium|website|analytics|google / cpc|google cpc")
    dimension = None
    filters = {}
    metric = None
    if has(r"\b(draft|write|prepare|save|generate|create)\b") and "report" in text:
        plan["scope"] = "report"
        return plan
    if (has(r"\b(?:conversion[- ]counting|counting (?:change|edit|setting|method))\b")
            and has(r"caus|explain|responsible|due to|was it|impact|attribut")
            and not (cpa or web or has(r"change history|full investigation"))):
        plan["scope"] = "counting_followup"
        return plan
    if has(r"\b(and|what about|how about|instead|now)\b") and device and not has(r"contribut|cpa|focus|spen|click|conversion|impression"):
        from app.agent.completeness import current_turn, get_executed_tools
        prior = messages[:-len(current_turn(messages))]
        tools = get_executed_tools(prior)
        if tools and tools[-1]["name"] == "grouped_metrics":
            args = tools[-1]["args"]
            if args["dimension"] == "device":
                metric = args.get("share")
                filters = args["filters"].copy()
    if (device or "device" in text) and share and has(r"spen|cost|click|conversion|impression|budget"):
        dimension = "device"
        if not has(r"previous|prior|week before|week.over.week|versus last|vs last"):
            compare = False
        metric = next((key for key in ["clicks", "impressions", "conversions"]
                       if key[:-1] in text), "spend")
    elif device and ("contribut" in text or (focused and not has(
            r"spen|click|impression|last week|\d{4}-\d\d-\d\d"))) and not web:
        plan.update(scope="device", device=device, allowed_tools=["contributions"])
        compare = True
    elif investigation or has(r"was it .*?(bid|budget|change)|conversion counting.*landing page"):
        plan["scope"] = "investigation"
        compare = True
    elif web:
        dimension = "landing_page" if has(r"landing[ -]?page") else "source_medium"
        path = re.search(r"(?:^|\s)(/[^\s,?]*)", question)
        if path and dimension == "landing_page" and (len(path[1]) > 1 or not has(r"\s/\s")):
            filters["landing_page"] = path[1]
        pair = re.search(r"\b([\w.]+)(?:/|\s+/\s+)([\w.]+)", text)
        if "organic" in text and has(r"cpc|paid"):
            pass  # Preserve distinct channels for mixed traffic requests.
        elif pair and pair[1] != "source":
            filters.update(session_source=pair[1], session_medium=pair[2])
        elif has(r"google (?:cpc|ads)|paid search"):
            filters.update(session_source="google", session_medium="cpc")
        elif "organic" in text and "paid" not in text:
            filters["session_medium"] = "organic"
            if "google" in text:
                filters["session_source"] = "google"
        elif has(r"\bcpc\b"):
            filters["session_medium"] = "cpc"
    elif has(r"change history|account changes|edits"):
        plan.update(scope="history", allowed_tools=["change_history"])
    elif cpa and "contribut" in text and "keyword" not in text and has(r"\b(campaigns?|devices?)\b"):
        groups = [key for term, key in (("campaign", "campaign_name"), ("device", "device"))
                  if term in text]
        plan.update(scope="comparison", breakdowns=groups,
                    allowed_tools=["compare_ads", "contributions"])
        compare = True
    elif device or ("device" in text and "campaign" not in text and not has("contribut")):
        dimension = "device"
    elif "keyword" in text and not has(r"top|contribut|rank"):
        dimension = "keyword"
    elif cpa and "campaign" not in text and "keyword" not in text and "device" not in text:
        if compare:
            plan.update(scope="comparison", allowed_tools=["compare_ads"])
        else:
            dimension = "search"
    elif "campaign" in text and not has(r"device|contribut|rank|top"):
        dimension = "campaign"

    if dimension:
        if dimension in ("landing_page", "source_medium") and not filters and has(r"\b(same|those|these|now|instead)\b"):
            from app.agent.completeness import current_turn, get_executed_tools
            prior = messages[:-len(current_turn(messages))]
            for tool in reversed(get_executed_tools(prior)):
                if tool["name"] in ("compare_website", "grouped_metrics"):
                    filters = {k: v for k, v in tool["data"].get("filters", {}).items()
                               if k in ("session_source", "session_medium") and v}
                    break
        if dimension == "search" or (dimension in ("device", "campaign") and "search" in text):
            filters["campaign_type"] = "SEARCH"
        plan.update(scope="grouped", allowed_tools=["grouped_metrics"],
                    group_args=dict(dimension=dimension, filters=filters, share=metric,
                                    device=device if dimension == "device" else None))
    if client and plan["scope"] != "general":
        try:
            plan["ranges"] = periods(messages, client, compare)
        except ValueError:
            plan["invalid_dates"] = True

    return plan


def planner_instruction(plan):

    if plan["scope"] == "device":

        return f"""
        INVESTIGATION SCOPE:

        The user requested a focused investigation
        of {plan['device']} performance.

        Execute the contributions tool with
        group_by="device".

        Preserve the previous comparison dates
        unless the user explicitly changes them.

        Do not execute campaign analysis,
        keyword analysis, change history,
        or GA4 analysis for this focused request.

        The backend will display the requested
        device's verified performance and contribution
        to overall Search CPA.
        """

    return """
    INVESTIGATION SCOPE:

    Select the tools required to answer
    the user's latest question.

    Complete all requested investigation phases.

    Avoid unrelated tool calls.
    """


def filter_tools(tools, plan):

    allowed = plan.get("allowed_tools")

    if allowed is None:
        return tools

    return [
        tool for tool in tools
        if tool.name in allowed
    ]
