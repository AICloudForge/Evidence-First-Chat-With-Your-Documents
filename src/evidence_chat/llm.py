"""Send questions to the chat model."""

import argparse
from dataclasses import dataclass

from openai import OpenAI

from evidence_chat.config import Settings, load_settings

SYSTEM_PROMPT = "You are a helpful assistant. Answer clearly in a few sentences."

@dataclass
class ChatResult:
    """The answer text, plus what the call used."""

    text: str
    input_tokens: int
    output_tokens: int
    finish_reason: str

def create_client(settings: Settings) -> OpenAI:
    """Create an OpenAI client that talks to Groq instead of OpenAI."""
    return OpenAI(
        api_key=settings.groq_api_key.get_secret_value(),
        base_url=settings.llm_base_url,
    )


def ask(
    client: OpenAI,
    model: str,
    question: str,
    reasoning_effort: str = "medium",
    max_tokens: int = 1024,
) -> ChatResult:
    """Send one question and return the answer with its token usage."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        reasoning_effort=reasoning_effort,
        max_completion_tokens=max_tokens,
    )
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
    args = parser.parse_args()

    settings = load_settings()
    result = ask(
        create_client(settings),
        settings.chat_model,
        args.question,
        args.effort,
        args.max_tokens,
    )

    print(result.text or "(empty answer)")
    print(
        f"\n[input: {result.input_tokens} tokens | output: {result.output_tokens} tokens"
        f" | finish: {result.finish_reason}]"
    )
    if result.finish_reason == "length":
        print("Warning: the answer was cut off. Try a higher --max-tokens.")