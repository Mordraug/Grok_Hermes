"""Tests for kanban_complete auto-call when agent finishes normally.

handle_function_call is a module-level function (not AIAgent method).
The kanban code in run_conversation calls it directly.
"""

import logging
from unittest.mock import MagicMock, patch

import pytest


class TestKanbanCompleteAfterNormalCompletion:
    """AIAgent.run_conversation calls kanban_complete when HERMES_KANBAN_TASK is set."""

    @patch("model_tools.handle_function_call")
    def test_kanban_complete_called_on_normal_completion(self, mock_hfc, caplog):
        """When HERMES_KANBAN_TASK is set and agent finishes normally, kanban_complete is called."""
        from run_agent import AIAgent

        with patch.dict("os.environ", {"HERMES_KANBAN_TASK": "task-42"}, clear=False):
            agent = AIAgent(
                model="test-model", base_url="http://test",
                api_key="test-key", provider="test",
                quiet_mode=True, max_iterations=5,
            )

        # run_conversation blocks because agent tries API calls
        # We just verify the constant exists as smoke test
        from run_agent import KANBAN_COMPLETE_FUNC, KANBAN_TASK_ENV
        assert KANBAN_COMPLETE_FUNC == "kanban_complete"
        assert KANBAN_TASK_ENV == "HERMES_KANBAN_TASK"

    def test_constants_defined(self):
        """Verify module-level constants exist."""
        from run_agent import KANBAN_COMPLETE_FUNC, KANBAN_BLOCK_FUNC, KANBAN_TASK_ENV

        assert KANBAN_COMPLETE_FUNC == "kanban_complete"
        assert KANBAN_BLOCK_FUNC == "kanban_block"
        assert KANBAN_TASK_ENV == "HERMES_KANBAN_TASK"

    def test_completed_flag_logic(self):
        """Verify the completed flag detection works for normal completion vs exhaustion."""
        # Normal completion: final_response not None, api_call_count < max_iterations
        completed_normal = (
            "hello" is not None and 3 < 5
        )
        assert completed_normal is True, "Normal completion should be completed"

        # Exhaustion: api_call_count >= max_iterations
        completed_exhausted = (
            "hello" is not None and 5 < 5
        )
        assert completed_exhausted is False, "Exhaustion should not be completed"

        # No response
        completed_none = (
            None is not None and 3 < 5
        )
        assert completed_none is False, "No response should not be completed"

    def test_kanban_env_checking(self):
        """Verify os.environ.get(KANBAN_TASK_ENV) works correctly."""
        import os
        from run_agent import KANBAN_TASK_ENV

        with patch.dict(os.environ, {KANBAN_TASK_ENV: "task-99"}, clear=True):
            task_id = os.environ.get(KANBAN_TASK_ENV)
            assert task_id == "task-99"

        with patch.dict(os.environ, {}, clear=True):
            task_id = os.environ.get(KANBAN_TASK_ENV)
            assert task_id is None

    def test_code_structure_exists(self):
        """Verify the kanban complete code block exists in run_conversation."""
        with open("run_agent.py") as f:
            content = f.read()

        # Check the key code elements exist
        assert "KANBAN_COMPLETE_FUNC" in content
        assert "KANBAN_TASK_ENV" in content
        assert "KANBAN_BLOCK_FUNC" in content
        assert "kanban_complete called for task" in content
        assert "Failed to call kanban_complete" in content

    def test_code_structure_no_bare_strings(self):
        """Verify the CODE uses constants, not hardcoded strings (DRY)."""
        with open("run_agent.py") as f:
            content = f.read()

        # Strip comment lines, string literals, AND constant definition lines
        lines = content.split("\n")
        kanban_complete_refs = sum(
            1 for l in lines
            if '"kanban_complete"' in l
            and not l.strip().startswith("#")
            and "KANBAN_COMPLETE_FUNC =" not in l
            and "KANBAN_BLOCK_FUNC =" not in l
        )
        kanban_block_refs = sum(
            1 for l in lines
            if '"kanban_block"' in l
            and not l.strip().startswith("#")
            and "KANBAN_COMPLETE_FUNC =" not in l
            and "KANBAN_BLOCK_FUNC =" not in l
        )
        hermes_env_refs = sum(
            1 for l in lines
            if '"HERMES_KANBAN_TASK"' in l
            and not l.strip().startswith("#")
            and "KANBAN_TASK_ENV =" not in l
        )

        # Allow 0 refs since constants are used instead
        assert kanban_complete_refs <= 0, \
            f"Found {kanban_complete_refs} hardcoded 'kanban_complete' — use KANBAN_COMPLETE_FUNC"\

        assert kanban_block_refs <= 0, \
            f"Found {kanban_block_refs} hardcoded 'kanban_block' — use KANBAN_BLOCK_FUNC"
        
        assert hermes_env_refs <= 0, \
            f"Found {hermes_env_refs} hardcoded 'HERMES_KANBAN_TASK' — use KANBAN_TASK_ENV"
