from app.llm import DEFAULT_MODEL, chat_params, model_name


def test_new_models_get_reasoning_off_and_old_ones_do_not():
    assert chat_params("gpt-6-luna", 0.3) == {"model": "gpt-6-luna", "temperature": 0.3, "reasoning_effort": "none"}
    assert "reasoning_effort" not in chat_params("gpt-4.1-mini", 0.3)


def test_env_overrides_the_default(monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "other")
    assert model_name() == "other"
    monkeypatch.setenv("OPENAI_MODEL", "")
    assert model_name() == DEFAULT_MODEL


def test_a_tool_call_waits_for_the_answer_to_a_question():
    from app.tools import acts_before_the_answer as held
    assert held("What's your first name? ", "book_job", {})
    assert held("Connect you now, or a callback?", "transfer_to_human", {"reason": "caller_request"})
    assert not held("", "check_slots", {})
    assert not held("Are you outside?", "transfer_to_human", {"reason": "safety"})
