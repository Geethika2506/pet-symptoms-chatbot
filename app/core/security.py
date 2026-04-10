import logging

from jwt import InvalidTokenError, decode

from app.core.config import settings
from app.data.models.auth import JwtPayload
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

logger = logging.getLogger(__name__)

security = HTTPBearer()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> JwtPayload:
    """Validate JWT token from request header."""
    token = credentials.credentials

    try:
        payload = decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        user_id: int = payload.get("sub")
        if user_id is None:
            raise ValueError("Invalid token payload")

        return JwtPayload(user_id=user_id)

    except (InvalidTokenError, ValueError) as e:
        logger.warning(f"Invalid token: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) from e
