
import sqlite3

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone
from contextlib import contextmanager

from app.config import validate_client


DB_PATH = Path(__file__).resolve().parent / "reports.db"


@contextmanager
def database():

    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                report_id TEXT PRIMARY KEY,
                client_id TEXT NOT NULL,
                session_id TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'draft'
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_reports_client
            ON reports(client_id, created_at)
        """)

        yield connection

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def save_report(
    client,
    session_id,
    title,
    content
):

    validate_client(client)

    if not title.strip():
        raise ValueError("Report title is required")

    if not content.strip():
        raise ValueError("Report content is required")

    report_id = str(uuid4())

    created_at = datetime.now(
        timezone.utc
    ).isoformat()

    with database() as connection:

        connection.execute("""
            INSERT INTO reports (
                report_id,
                client_id,
                session_id,
                title,
                content,
                created_at,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            report_id,
            client,
            session_id,
            title.strip(),
            content,
            created_at,
            "draft"
        ))

        drafts = DB_PATH.parent / "drafts"
        drafts.mkdir(exist_ok=True)
        with (drafts / f"{report_id}.md").open("x", encoding="utf-8") as draft:
            draft.write(f"# {title.strip()}\n\nStatus: Draft\n\n{content}")

    return {
        "report_id": report_id,
        "client_id": client,
        "session_id": session_id,
        "title": title.strip(),
        "created_at": created_at,
        "status": "draft"
    }


def list_reports(client):

    validate_client(client)

    with database() as connection:

        rows = connection.execute("""
            SELECT
                report_id,
                client_id,
                session_id,
                title,
                created_at,
                status
            FROM reports
            WHERE client_id = ?
            ORDER BY created_at DESC
        """, (client,)).fetchall()

    return [
        dict(row) for row in rows
    ]


def get_report(client, report_id):

    validate_client(client)

    with database() as connection:

        row = connection.execute("""
            SELECT *
            FROM reports
            WHERE client_id = ?
            AND report_id = ?
        """, (
            client,
            report_id
        )).fetchone()

    if row is None:
        raise FileNotFoundError("Report not found")

    return dict(row)