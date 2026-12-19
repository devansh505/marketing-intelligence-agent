
from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.responses import Response

from pydantic import BaseModel, Field

from app.security.auth import get_current_client

from app.reports.store import (
    save_report,
    list_reports,
    get_report
)

from app.reports.source import (
    get_investigation_response
)


router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


class ReportRequest(BaseModel):

    session_id: str = Field(
        min_length=1,
        max_length=100
    )

    title: str = Field(
        min_length=1,
        max_length=200
    )


@router.post("", status_code=201)
def create_report(
    request: ReportRequest,
    client: str = Depends(get_current_client)
):

    try:

        content = get_investigation_response(
            client,
            request.session_id
        )

        return save_report(
            client,
            request.session_id,
            request.title,
            content
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("")
def reports(
    client: str = Depends(get_current_client)
):

    return {
        "reports": list_reports(client)
    }


@router.get("/{report_id}")
def report_details(
    report_id: str,
    client: str = Depends(get_current_client)
):

    try:

        return get_report(
            client,
            report_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )


@router.get("/{report_id}/download")
def download_report(
    report_id: str,
    client: str = Depends(get_current_client)
):

    try:

        report = get_report(
            client,
            report_id
        )

    except FileNotFoundError:

        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )

    content = (
        "# " + report["title"] + "\n\n"
        + "Client: " + report["client_id"] + "\n\n"
        + "Status: Draft\n\n"
        + "Created: " + report["created_at"] + "\n\n"
        + "---\n\n"
        + report["content"]
    )

    return Response(
        content=content,
        media_type="text/markdown",
        headers={
            "Content-Disposition": (
                "attachment; filename="
                f"report-{report['report_id']}.md"
            ),
            "Cache-Control": "no-store"
        }
    )
