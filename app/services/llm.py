import logging

from langchain_core.messages import HumanMessage
from openai import AsyncOpenAI

from app.core.config import settings
from app.core.exceptions import LLMError

logger = logging.getLogger(__name__)

_openai_client = AsyncOpenAI(api_key=settings.openai_api_key)


class TokenUsage:
    """Track token usage from LLM calls."""
    def __init__(self):
        self.total_tokens = 0
        self.details: dict[str, dict] = {}

    def add(self, model: str, input_tokens: int, output_tokens: int):
        if model not in self.details:
            self.details[model] = {"input": 0, "output": 0, "calls": 0}
        self.details[model]["input"] += input_tokens
        self.details[model]["output"] += output_tokens
        self.details[model]["calls"] += 1
        self.total_tokens += input_tokens + output_tokens


async def structured_call(
    model: str,
    messages: list,
    response_model: type,
    reasoning: str = "low",
) -> tuple:
    """
    Make a structured LLM call with response validation.
    
    Returns: (parsed_response, token_usage)
    """
    try:
        # Convert LangChain messages to OpenAI format
        formatted_messages = []
        for msg in messages:
            if hasattr(msg, 'type'):  # LangChain message
                role = "system" if msg.type == "system" else "user"
                content = msg.content if hasattr(msg, 'content') else str(msg)
            else:  # Already formatted
                role = msg.get("role", "user")
                content = msg.get("content", "")
            formatted_messages.append({"role": role, "content": content})
        
        # Use standard API
        response = await _openai_client.chat.completions.create(
            model=model,
            max_tokens=2000,
            messages=formatted_messages,
            temperature=0,
        )

        # Parse response
        content = response.choices[0].message.content if response.choices else "{}"
        parsed = response_model.model_validate_json(content)

        # Track tokens
        usage = TokenUsage()
        usage.add(model, response.usage.prompt_tokens, response.usage.completion_tokens)

        return parsed, usage

    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        raise LLMError(f"LLM structured call failed: {e}") from e


# Convenience functions
async def gpt4_vision(messages: list, response_model: type) -> tuple:
    """Vision model call (gpt-4o-mini)."""
    return await structured_call("gpt-4o-mini", messages, response_model)


async def gpt4_text(messages: list, response_model: type, reasoning: str = "low") -> tuple:
    """Text model call (gpt-4o-mini)."""
    return await structured_call("gpt-4o-mini", messages, response_model, reasoning=reasoning)
