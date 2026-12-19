from app.data.loader import load_data
from app.tools.google_ads import filter_dates


def get_ga4_traffic(
    session_client, requested_client, start_date, end_date
):
    data = load_data(
        session_client,
        requested_client,
        "ga4_source_medium.json"
    )

    return filter_dates(
        data["rows"], start_date, end_date
    )


def get_landing_pages(
    session_client, requested_client, start_date, end_date
):
    data = load_data(
        session_client,
        requested_client,
        "ga4_landing_page.json"
    )

    return filter_dates(
        data["rows"], start_date, end_date
    )