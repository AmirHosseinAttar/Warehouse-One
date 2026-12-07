from types import SimpleNamespace

import pytest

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
