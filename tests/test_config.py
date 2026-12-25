import pytest

from evidence_chat.config import ConfigError, load_settings

FAKE_KEY = "fake-key-for-tests"


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    """Keep the real environment out of the tests."""
    for name in ("GROQ_API_KEY", "LLM_BASE_URL", "CHAT_MODEL", "EMBEDDING_MODEL"):
        monkeypatch.delenv(name, raising=False)


def test_reads_key_and_defaults_from_env_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(f"GROQ_API_KEY={FAKE_KEY}\n", encoding="utf-8")

    settings = load_settings(env_file)

    assert settings.groq_api_key.get_secret_value() == FAKE_KEY
    assert settings.chat_model == "openai/gpt-oss-120b"


def test_environment_variable_changes_the_model(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    monkeypatch.setenv("CHAT_MODEL", "openai/gpt-oss-20b")

    assert load_settings(None).chat_model == "openai/gpt-oss-20b"


def test_missing_key_gives_clear_error():
    with pytest.raises(ConfigError, match="GROQ_API_KEY"):
        load_settings(None)


@pytest.mark.parametrize("value", ["", "   "])
def test_blank_key_is_rejected(monkeypatch, value):
    monkeypatch.setenv("GROQ_API_KEY", value)

    with pytest.raises(ConfigError, match="GROQ_API_KEY"):
        load_settings(None)


def test_key_is_not_shown_when_printed(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", FAKE_KEY)
    settings = load_settings(None)

    assert FAKE_KEY not in str(settings)
    assert FAKE_KEY not in repr(settings)
