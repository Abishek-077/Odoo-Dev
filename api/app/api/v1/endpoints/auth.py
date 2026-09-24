from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.core.security import authenticate_client, create_access_token
from app.schemas.auth import TokenRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/token", response_model=TokenResponse)
async def issue_token(
    payload: TokenRequest,
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenResponse:
    authenticate_client(settings, payload.client_id, payload.client_secret)
    token, expires_in = create_access_token(settings, payload.client_id)
    return TokenResponse(access_token=token, expires_in=expires_in)
