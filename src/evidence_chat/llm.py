"""Send questions to the chat model."""

import sys

from openai import OpenAI

from evidence_chat.config import Settings, load_settings

SYSTEM_PROMPT = "You are a helpful assistant. Answer clearly in a few sentences."


def create_client(settings: Settings) -> OpenAI:
    """Create an OpenAI client that talks to Groq instead of OpenAI."""
    return OpenAI(
        api_key=settings.groq_api_key.get_secret_value(),
        base_url=settings.llm_base_url,
    )


def ask(client: OpenAI, model: str, question: str) -> str:
    """Send one question and return the answer text."""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
    )
    return response.choices[0].message.content or ""


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What is SAP CAP?"
    print(f"Question: {question}")
    settings = load_settings()
    client = create_client(settings)
    print(ask(client, settings.chat_model, question))