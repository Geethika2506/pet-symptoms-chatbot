from pydantic import BaseModel


class JwtPayload(BaseModel):
    """Decoded JWT token payload."""
    user_id: int
