from datetime import date
from app.data.loader import load_data


def filter_dates(rows, start_date, end_date, field="date"):
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:
        raise ValueError("Invalid date range")

    return [
        row for row in rows
        if start <= date.fromisoformat(row[field][:10]) <= end
    ]


def get_campaign_metrics(
    session_client, requested_client, start_date, end_date
):
    data = load_data(
        session_client,
        requested_client,
        "ads_campaign_daily.json"
    )

    return filter_dates(data["rows"], start_date, end_date)


def get_keyword_metrics(
    session_client, requested_client, start_date, end_date
):
    data = load_data(
        session_client,
        requested_client,
        "ads_keyword_daily.json"
    )

    return filter_dates(data["rows"], start_date, end_date)


def get_change_history(
    session_client, requested_client, start_date, end_date
):
    data = load_data(
        session_client,
        requested_client,
        "ads_change_history.json"
    )

    return filter_dates(
        data["rows"], start_date, end_date, "timestamp_utc"
    )