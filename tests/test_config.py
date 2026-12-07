from types import SimpleNamespace

import config


def test_setting_reads_streamlit_cloud_secrets_when_environment_is_empty(monkeypatch):
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    monkeypatch.setattr(config, "st", SimpleNamespace(secrets={"NVIDIA_API_KEY": "cloud-secret"}))

    assert config._setting("NVIDIA_API_KEY") == "cloud-secret"


def test_environment_variable_takes_precedence_over_streamlit_secret(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "local-secret")
    monkeypatch.setattr(config, "st", SimpleNamespace(secrets={"NVIDIA_API_KEY": "cloud-secret"}))

    assert config._setting("NVIDIA_API_KEY") == "local-secret"


def test_setting_uses_default_when_no_secret_store_is_configured(monkeypatch):
    monkeypatch.delenv("MISSING_SETTING", raising=False)
    monkeypatch.setattr(config, "st", SimpleNamespace(secrets={}))

    assert config._setting("MISSING_SETTING", "fallback") == "fallback"
