
from datetime import date, timedelta

from app.data.loader import load_data


def get_date_context(client):

    metadata = load_data(
        client,
        client,
        "meta.json"
    )

    if metadata.get("client_id") != client:
        raise PermissionError(
            "Dataset client mismatch"
        )

    start = date.fromisoformat(
        metadata["data_start"]
    )

    end = date.fromisoformat(
        metadata["data_end"]
    )

    if start > end:
        raise ValueError(
            "Invalid dataset date range"
        )

    # Find the latest completed Sunday.

    offset = (end.weekday() - 6) % 7

    current_end = end - timedelta(
        days=offset
    )

    current_start = current_end - timedelta(
        days=6
    )

    previous_end = current_start - timedelta(
        days=1
    )

    previous_start = previous_end - timedelta(
        days=6
    )

    return {
        "client_id": client,
        "client_name": metadata.get(
            "client_name", client
        ),
        "currency": metadata.get("currency"),
        "timezone": metadata.get("timezone"),
        "data_start": start.isoformat(),
        "data_end": end.isoformat(),
        "old_start": previous_start.isoformat(),
        "old_end": previous_end.isoformat(),
        "new_start": current_start.isoformat(),
        "new_end": current_end.isoformat(),
        "comparison_available": (
            previous_start >= start
        )
    }


def build_date_instruction(client):

    context = get_date_context(client)

    instruction = f"""
    Dataset coverage:
    {context['data_start']} to {context['data_end']}.

    Account timezone:
    {context['timezone']}.

    Account currency:
    {context['currency']}.

    Weeks run Monday to Sunday.

    Relative dates are anchored to the
    latest available dataset date,
    not the system date.
    """

    if context["comparison_available"]:

        instruction += f"""

        Latest complete week:
        {context['new_start']} to {context['new_end']}.

        Previous complete week:
        {context['old_start']} to {context['old_end']}.

        Interpret last week as the latest
        complete week in the dataset.

        Preserve previous comparison dates
        for follow-up questions unless the
        user explicitly changes them.
        """

    else:

        instruction += """

        The dataset does not cover two
        complete comparison weeks.

        Do not invent unavailable records.

        Ask for an available date range
        or explain the data limitation.
        """

    return instruction
