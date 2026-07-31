from app.config import build_runtime


def _clear_model_env(monkeypatch) -> None:
    for key in ("OPENAI_BASE_URL", "OPENAI_API_KEY", "OPENAI_MODEL"):
        monkeypatch.delenv(key, raising=False)


def test_missing_api_key_falls_back_to_demo_mode(monkeypatch) -> None:
    _clear_model_env(monkeypatch)
    monkeypatch.setenv("OPENAI_BASE_URL", "https://api.deepseek.com")
    monkeypatch.setenv("OPENAI_MODEL", "deepseek-chat")

    runtime = build_runtime()
    assert runtime.mode == "demo"
    assert runtime.llm_model is None


def test_all_env_vars_enable_llm_mode(monkeypatch) -> None:
    _clear_model_env(monkeypatch)
    monkeypatch.setenv("OPENAI_BASE_URL", "https://api.deepseek.com")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("OPENAI_MODEL", "deepseek-chat")

    runtime = build_runtime()
    assert runtime.mode == "llm"
    assert runtime.llm_model is not None


def test_no_env_at_all_uses_demo_mode(monkeypatch) -> None:
    _clear_model_env(monkeypatch)

    assert build_runtime().mode == "demo"
