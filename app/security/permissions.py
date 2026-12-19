def check_permission(session_client, requested_client):
    if session_client != requested_client:
        raise PermissionError("Cross-client access denied")

    return True