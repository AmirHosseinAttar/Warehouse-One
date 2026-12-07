from types import SimpleNamespace

import pytest
import httpx
from openai import APIConnectionError, APIStatusError

import ai_engine
from email_samples import get_sample
from email_classifier import classify_email_demo


def test_missing_api_key_explains_demo_path(monkeypatch):
    monkeypatch.setattr(ai_engine, "settings", SimpleNamespace(openai_api_key=None, openai_model="gpt-4o-mini"))
    with pytest.raises(ai_engine.AIProcessingError, match="No API key is configured"):
        ai_engine.process_email("Hello, I need help with my customer order please.")


def test_prepared_sample_is_explicitly_labelled_as_demo(monkeypatch):
    monkeypatch.setattr(ai_engine, "settings", SimpleNamespace(openai_api_key=None, openai_model="gpt-4o-mini"))
    sample = get_sample("return_en")
    analysis = classify_email_demo(sample.email)
    result = ai_engine.process_email(sample.email, demo_sample_result=(analysis, sample.expected_response))
    assert result.processing_mode == "Prepared sample demo"
    assert result.response_draft == sample.expected_response
    assert result.human_approved is False


def test_nvidia_provider_uses_its_own_key_model_and_endpoint(monkeypatch):
    monkeypatch.setattr(ai_engine, "settings", SimpleNamespace(
        openai_api_key="openai-key", openai_model="gpt-4o-mini",
        nvidia_api_key="nvidia-key", nvidia_model="nvidia/nemotron-3.5-lightning-30b-a3b",
        nvidia_base_url="https://integrate.api.nvidia.com/v1",
    ))

    assert ai_engine._provider_config("NVIDIA") == (
        "nvidia-key", "nvidia/nemotron-3.5-lightning-30b-a3b", "https://integrate.api.nvidia.com/v1"
    )
    assert ai_engine._provider_config("OpenAI") == ("openai-key", "gpt-4o-mini", None)


def test_nvidia_requests_disable_reasoning_for_structured_outputs():
    assert ai_engine._provider_request_options("NVIDIA") == {
        "extra_body": {"chat_template_kwargs": {"enable_thinking": False}}
    }
    assert ai_engine._provider_request_options("OpenAI") == {}


@pytest.mark.parametrize("provider", ["OpenAI", "NVIDIA"])
def test_provider_connection_check_sends_minimal_live_request(monkeypatch, provider):
    settings = SimpleNamespace(
        openai_api_key="openai-key", openai_model="gpt-4o-mini",
        nvidia_api_key="nvidia-key", nvidia_model="nvidia/nemotron-3.5-lightning-30b-a3b",
        nvidia_base_url="https://integrate.api.nvidia.com/v1",
    )
    monkeypatch.setattr(ai_engine, "settings", settings)
    calls = []

    class FakeCompletions:
        def create(self, **kwargs):
            calls.append(kwargs)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="OK"))])

    class FakeOpenAI:
        def __init__(self, **kwargs):
            calls.append(kwargs)
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr(ai_engine, "OpenAI", FakeOpenAI)
    result = ai_engine.test_provider_connection(provider)

    assert "Connection successful" in result
    expected_key = settings.nvidia_api_key if provider == "NVIDIA" else settings.openai_api_key
    assert calls[0]["api_key"] == expected_key
    assert calls[1]["model"] == ai_engine._provider_config(provider)[1]
    assert calls[1]["max_tokens"] == 8
    if provider == "NVIDIA":
        assert calls[0]["base_url"] == settings.nvidia_base_url
        assert calls[1]["extra_body"]["chat_template_kwargs"]["enable_thinking"] is False


def test_provider_connection_check_reports_missing_key(monkeypatch):
    monkeypatch.setattr(ai_engine, "settings", SimpleNamespace(
        openai_api_key=None, openai_model="gpt-4o-mini"
    ))
    with pytest.raises(ai_engine.AIProcessingError, match="OPENAI_API_KEY is not configured"):
        ai_engine.test_provider_connection("OpenAI")


def test_live_processing_converts_connection_failure_to_clear_message(monkeypatch):
    monkeypatch.setattr(ai_engine, "settings", SimpleNamespace(
        openai_api_key="configured", openai_model="gpt-4o-mini"
    ))
    request = httpx.Request("POST", "https://api.openai.com/v1/chat/completions")
    monkeypatch.setattr(ai_engine, "_analyze_live", lambda *_args: (_ for _ in ()).throw(APIConnectionError(request=request)))
    with pytest.raises(ai_engine.AIProcessingError, match="Could not connect to the AI service"):
        ai_engine.process_email("Hello, I need help with my customer order please.")


def test_live_processing_explains_retired_nvidia_model(monkeypatch):
    monkeypatch.setattr(ai_engine, "settings", SimpleNamespace(
        openai_api_key=None, openai_model="gpt-4o-mini", nvidia_api_key="configured",
        nvidia_model="retired/model", nvidia_base_url="https://integrate.api.nvidia.com/v1",
    ))
    request = httpx.Request("POST", "https://integrate.api.nvidia.com/v1/chat/completions")
    response = httpx.Response(410, request=request)
    error = APIStatusError("Gone", response=response, body=None)
    monkeypatch.setattr(ai_engine, "_analyze_live", lambda *_args: (_ for _ in ()).throw(error))
    with pytest.raises(ai_engine.AIProcessingError, match="retired/model.*HTTP 410"):
        ai_engine.process_email("Hello, I need help with my customer order please.", provider="NVIDIA")
