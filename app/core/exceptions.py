class ChefiApiError(Exception):
    """External service (chefi-api) error."""
    pass


class LLMError(Exception):
    """LLM (OpenAI) call failed."""
    pass


class ValidationError(Exception):
    """Input validation failed."""
    pass


class DatabaseError(Exception):
    """Database operation failed."""
    pass
