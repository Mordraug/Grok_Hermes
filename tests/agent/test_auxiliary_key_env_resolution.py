"""Test key_env: prefix resolution in auxiliary task provider model resolution."""

import os
import pytest
from unittest.mock import patch


class TestKeyEnvResolution:
    """Tests for the key_env: prefix resolution bugfix.

    Bug: auxiliary.<task>.api_key with value "key_env:OPENROUTER_API_KEY" was
    passed as a literal string to the OpenAI client, causing HTTP 401 errors.
    The fix resolves the prefix to the actual env var value in
    _resolve_task_provider_model().
    """

    def test_resolve_key_env_prefix_with_base_url_and_api_key(self):
        """key_env:OPENROUTER_API_KEY should resolve to the actual value.

        When both base_url and api_key (after key_env: resolution) are set,
        _resolve_task_provider_model returns provider="custom" with the
        resolved api_key -- not the literal "key_env:..." string.
        """
        from agent.auxiliary_client import _resolve_task_provider_model

        task_config = {
            "provider": "openrouter",
            "model": "nvidia/nemotron-3-nano-30b-a3b:free",
            "base_url": "https://openrouter.ai/api/v1",
            "api_key": "key_env:OPENROUTER_API_KEY",
        }

        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-test-or-key-12345"}, clear=False):
            with patch("agent.auxiliary_client._get_auxiliary_task_config", return_value=task_config):
                provider, model, base_url, api_key, api_mode = _resolve_task_provider_model(
                    task="title_generation"
                )

        # After resolution, both base_url and api_key are set,
        # so the function returns "custom" with the resolved key
        assert provider == "custom"
        assert model == "nvidia/nemotron-3-nano-30b-a3b:free"
        assert base_url == "https://openrouter.ai/api/v1"
        assert api_key == "sk-test-or-key-12345"

    def test_resolve_key_env_prefix_without_base_url(self):
        """When key_env: resolves but no base_url is set, provider is
        returned as-is. The provider resolves its own credentials."""
        from agent.auxiliary_client import _resolve_task_provider_model

        task_config = {
            "provider": "openrouter",
            "model": "nvidia/nemotron-3-nano-30b-a3b:free",
            "base_url": "",
            "api_key": "key_env:OPENROUTER_API_KEY",
        }

        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-test-or-key-12345"}, clear=False):
            with patch("agent.auxiliary_client._get_auxiliary_task_config", return_value=task_config):
                provider, model, base_url, api_key, api_mode = _resolve_task_provider_model(
                    task="title_generation"
                )

        # No base_url → falls to "cfg_provider and cfg_provider != auto"
        # which returns the provider to resolve its own credentials
        assert provider == "openrouter"

    def test_resolve_key_env_missing_env_var(self):
        """When the env var referenced by key_env: does not exist, api_key
        should resolve to None (not the literal key_env: string)."""
        from agent.auxiliary_client import _resolve_task_provider_model

        task_config = {
            "provider": "openrouter",
            "model": "nvidia/nemotron-3-super-120b-a12b:free",
            "base_url": "https://openrouter.ai/api/v1",
            "api_key": "key_env:NONEXISTENT_KEY_12345",
        }

        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("NONEXISTENT_KEY_12345", None)
            with patch("agent.auxiliary_client._get_auxiliary_task_config", return_value=task_config):
                provider, model, base_url, api_key, api_mode = _resolve_task_provider_model(
                    task="compression"
                )

        # Missing env var → cfg_api_key resolves to None →
        # only base_url is set → "cfg_base_url and cfg_provider" branch
        assert provider == "openrouter"
        assert base_url == "https://openrouter.ai/api/v1"
        # api_key should NOT be the literal "key_env:NONEXISTENT_KEY_12345"
        assert api_key is None

    def test_plain_api_key_not_affected(self):
        """A plain api_key value (without key_env: prefix) should pass
        through unchanged -- not mangled by the key_env resolution."""
        from agent.auxiliary_client import _resolve_task_provider_model

        task_config = {
            "provider": "gemini",
            "model": "gemini-2.5-flash",
            "api_key": "AIzaTestPlainKey123",
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        }

        with patch("agent.auxiliary_client._get_auxiliary_task_config", return_value=task_config):
            provider, model, base_url, api_key, api_mode = _resolve_task_provider_model(
                task="vision"
            )

        # Plain api_key (no key_env: prefix) + base_url → "custom" with
        # the api_key passed through unchanged
        assert provider == "custom"
        assert api_key == "AIzaTestPlainKey123"
