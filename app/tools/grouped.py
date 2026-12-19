from collections import defaultdict

from app.data.loader import load_data
from app.tools.google_ads import filter_dates
from app.tools.ga4_analysis import summarize_ga4
from app.tools.calculations import divide, summarize_metrics


DIMENSIONS = {
    "landing_page": ("ga4_landing_page.json", ("landing_page", "session_source", "session_medium")),
    "source_medium": ("ga4_source_medium.json", ("session_source", "session_medium")),
    "search": ("ads_campaign_daily.json", ("campaign_type",)),
    "campaign": ("ads_campaign_daily.json", ("campaign_id", "campaign_name")),
    "keyword": ("ads_keyword_daily.json", ("campaign_id", "ad_group", "keyword", "match_type")),
    "device": ("ads_campaign_daily.json", ("device",)),
}


def summarize_groups(client, start, end, dimension, filters, share=None, device=None):
    filename, keys = DIMENSIONS[dimension]
    web = filename.startswith("ga4_")
    if (share or device) and dimension != "device":
        raise ValueError("Device breakdown required")
    if not filters.keys() <= set(keys) | ({"campaign_type"} if dimension in {"campaign", "device"} else set()):
        raise ValueError("Unsupported filter")
    if "device" in filters:
        raise ValueError("Use device separately to preserve the denominator")
    rows = filter_dates(load_data(client, client, filename)["rows"], start, end)
    groups = defaultdict(list)
    selected = []
    for row in rows:
        if all(str(row[k]).casefold() == v.casefold() for k, v in filters.items()):
            selected.append(row)
            key = tuple(row[k] for k in keys)
            groups[key].append(row)

    total = summarize_metrics(selected) if share and selected else None
    output = []
    for key, records in sorted(groups.items(), key=lambda item: str(item[0])):
        if device and key[0] != device:
            continue
        metrics = summarize_ga4(records) if web else summarize_metrics(records)
        if share:
            metrics["share_percent"] = divide(100 * metrics[share], total[share])
        output.append({"key": list(key), "metrics": metrics})

    formulas = ({"sessions": "sum(sessions)", "conversions": "sum(key_event_conversions)",
                 "revenue": "sum(purchase_revenue)"} if web else
                {"spend": "sum(cost)", "clicks": "sum(clicks)", "impressions": "sum(impressions)",
                 "conversions": "sum(conversions)", "cpa": "sum(cost) / sum(conversions)"})
    if share:
        formulas["share_percent"] = f"100 * device {share} / all matching devices {share}"
    return {
        "client_id": client, "source": filename, "period": [start, end],
        "dimension": dimension, "filters": filters, "device": device,
        "share": share, "denominator": total, "groups": output, "formulas": formulas,
    }
