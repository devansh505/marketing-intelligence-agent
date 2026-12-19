
import os
import re

from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = Path(
    os.getenv(
        "FIXTURES_DIR",
        str(ROOT / "fixtures")
    )
).resolve()


def get_available_clients():

    if not DATA_DIR.is_dir():
        return set()

    clients = set()

    for folder in DATA_DIR.iterdir():

        if not folder.is_dir():
            continue

        if folder.is_symlink():
            continue

        if folder.resolve().parent != DATA_DIR:
            continue

        if not re.fullmatch(
            r"[a-zA-Z0-9_-]+",
            folder.name
        ):
            continue

        if not (folder / "meta.json").is_file():
            continue

        clients.add(folder.name)

    return clients


def validate_client(client):

    if client not in get_available_clients():
        raise PermissionError("Invalid client")

    return True


def get_client_tokens():

    tokens = {}

    for client in get_available_clients():

        variable = (
            client.upper() + "_ACCESS_TOKEN"
        )

        token = os.getenv(variable)

        if token:
            tokens[client] = token

    if len(set(tokens.values())) != len(tokens):

        raise RuntimeError(
            "Duplicate client access tokens"
        )

    return tokens
