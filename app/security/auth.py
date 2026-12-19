
from secrets import compare_digest

from fastapi import Depends, HTTPException

from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from app.config import get_client_tokens


security = HTTPBearer(auto_error=False)


def get_current_client(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    tokens = get_client_tokens()

    for client, token in tokens.items():

        if compare_digest(
            credentials.credentials.encode("utf-8"),
            token.encode("utf-8")
        ):

            return client

    raise HTTPException(
        status_code=401,
        detail="Invalid access token"
    )
