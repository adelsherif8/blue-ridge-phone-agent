"""Which OpenAI model Sam runs on, in one place for the phone bot, the call log and the evals."""

import os

DEFAULT_MODEL = "gpt-6-luna"  # gpt-4.1-mini shuts down on 14 January 2027


def model_name() -> str:
    return os.getenv("OPENAI_MODEL") or DEFAULT_MODEL


def chat_params(model: str, temperature: float) -> dict:
    """GPT-5 and later only take tools and a temperature in Chat Completions with reasoning switched off."""
    params: dict = {"model": model, "temperature": temperature}
    if not model.startswith(("gpt-4", "gpt-3")):
        params["reasoning_effort"] = "none"
    return params
