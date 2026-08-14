from typing import Optional, List, Dict, Any
import openai
from app.core.config import settings

class LLMService:
    def __init__(self, mock: bool = False):
        self.mock = mock
        if not mock and settings.LLM_API_KEY:
            self.client = openai.OpenAI(
                api_key=settings.LLM_API_KEY,
                base_url=settings.LLM_BASE_URL if settings.LLM_BASE_URL else None
            )
        else:
            self.client = None

    def generate_response(self, system_prompt: str, user_prompt: str, tools: Optional[List[Dict]] = None, messages: Optional[List[Dict]] = None) -> Any:
        if self.mock:
            return "This is a mocked LLM response for testing purposes."

        if not self.client:
            return "Error: LLM API key not configured. Please configure LLM_API_KEY in .env."

        if messages is None:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]

        import time
        max_retries = 3
        backoff_factor = 2.0

        for attempt in range(max_retries):
            try:
                kwargs = {
                    "model": settings.LLM_MODEL,
                    "messages": messages,
                    "temperature": 0.0
                }
                if tools:
                    kwargs["tools"] = tools
                    kwargs["tool_choice"] = "auto"

                response = self.client.chat.completions.create(**kwargs)
                return response # Return the full response so orchestrator can get usage
            except (openai.APITimeoutError, openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError) as e:
                if attempt == max_retries - 1:
                    return f"Error communicating with LLM after retries: {str(e)}"
                time.sleep(backoff_factor ** attempt)
            except openai.AuthenticationError as e:
                return f"Error: LLM Authentication Failed: {str(e)}"
            except openai.BadRequestError as e:
                return f"Error: LLM Bad Request (e.g. invalid schema): {str(e)}"
            except Exception as e:
                return f"Error communicating with LLM: {str(e)}"
