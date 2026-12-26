"""Send questions to the chat model."""

import argparse
from dataclasses import dataclass
import sys
from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

from evidence_chat.config import ConfigError, Settings, load_settings

SYSTEM_PROMPT = "You are a helpful assistant. Answer clearly in a few sentences."
class LLMError(Exception):
    """The model could not answer. The message is safe to show to a user."""

@dataclass
class ChatResult:
    """The answer text, plus what the call used."""

    text: str
    input_tokens: int
    output_tokens: int
    finish_reason: str

def create_client(settings: Settings, timeout: float = 30.0) -> OpenAI:
    """Create an OpenAI client that talks to Groq instead of OpenAI."""
    return OpenAI(
        api_key=settings.groq_api_key.get_secret_value(),
        base_url=settings.llm_base_url,
        timeout=timeout,
        max_retries=2,
    )


def ask(
    client: OpenAI,
    model: str,
    question: str,
    reasoning_effort: str = "medium",
    max_tokens: int = 1024,
) -> ChatResult:
    """Send one question and return the answer with its token usage."""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": question},
            ],
            reasoning_effort=reasoning_effort,
            max_completion_tokens=max_tokens,
        )
    except AuthenticationError as error:
        raise LLMError("Groq rejected the API key. Check GROQ_API_KEY in .env.") from error
    except RateLimitError as error:
        wait = error.response.headers.get("retry-after", "a few")
        raise LLMError(f"Groq rate limit reached. Try again in {wait} seconds.") from error
    except APITimeoutError as error:
        raise LLMError("Groq took too long to answer. Try again.") from error
    except APIConnectionError as error:
        raise LLMError("Could not reach Groq. Check your internet connection.") from error
    except APIStatusError as error:
        raise LLMError(f"Groq returned an error (status {error.status_code}).") from error
    choice = response.choices[0]
    return ChatResult(
        text=choice.message.content or "",
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens,
        finish_reason=choice.finish_reason,
    )

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ask the chat model a question.")
    parser.add_argument("question")
    parser.add_argument("--effort", choices=["low", "medium", "high"], default="medium")
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args()

    try:
        settings = load_settings()
        result = ask(
            create_client(settings, args.timeout),
            settings.chat_model,
            args.question,
            args.effort,
            args.max_tokens,
        )
    except (ConfigError, LLMError) as error:
        sys.exit(f"Error: {error}")

    print(result.text or "(empty answer)")
    print(
        f"\n[input: {result.input_tokens} tokens | output: {result.output_tokens} tokens"
        f" | finish: {result.finish_reason}]"
    )
    if result.finish_reason == "length":
        print("Warning: the answer was cut off. Try a higher --max-tokens.")