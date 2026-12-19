
import json

from app.config import (
    DATA_DIR,
    validate_client
)

from app.security.permissions import (
    check_permission
)


ALLOWED_FILES = {
    "meta.json",
    "ads_campaign_daily.json",
    "ads_keyword_daily.json",
    "ads_change_history.json",
    "ga4_source_medium.json",
    "ga4_landing_page.json"
}


def load_data(
    session_client,
    requested_client,
    filename
):

    check_permission(
        session_client,
        requested_client
    )

    validate_client(requested_client)

    if filename not in ALLOWED_FILES:

        raise PermissionError(
            "File access denied"
        )

    folder = DATA_DIR / requested_client

    path = folder / filename

    if folder.is_symlink() or path.is_symlink():

        raise PermissionError(
            "Unsafe file path"
        )

    if folder.resolve().parent != DATA_DIR:

        raise PermissionError(
            "Invalid client folder"
        )

    if path.resolve().parent != folder.resolve():

        raise PermissionError(
            "Invalid file path"
        )

    if not path.is_file():

        raise FileNotFoundError(
            "Dataset file not found"
        )

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    if data.get("client_id") != requested_client:
        raise PermissionError("Dataset client mismatch")
    if filename != "meta.json":
        meta = load_data(session_client, requested_client, "meta.json")
        account = "ga4_property" if filename.startswith("ga4_") else "google_ads_customer_id"
        if account in data and data[account] != meta.get(account):
            raise PermissionError("Dataset account mismatch")
    return data
