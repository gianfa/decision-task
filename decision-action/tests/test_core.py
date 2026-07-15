#!/usr/bin/env python3
"""Smoke tests for decision.py core functions."""

import sys
import json
import tempfile
from pathlib import Path

# Add src to path so we can import decision module
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from decision import (
    validate_config,
    resolve_case,
    extract_declared_action,
    strip_json_fence,
    collect_evidence,
)


def test_validate_config_valid():
    """Test that valid config passes validation."""
    config = {
        "decision": {
            "name": "test-decision",
            "description": "A test decision",
            "sources": ["test.log"],
            "cases": [
                {
                    "name": "case-1",
                    "if": "Something happened",
                    "then": {
                        "run": {
                            "continue": {}
                        }
                    }
                }
            ]
        }
    }

    is_valid, error = validate_config(config)
    assert is_valid, f"Valid config should pass: {error}"
    print("✓ test_validate_config_valid passed")


def test_validate_config_missing_name():
    """Test that config without decision.name fails."""
    config = {
        "decision": {
            "description": "No name",
            "sources": ["test.log"],
            "cases": []
        }
    }

    is_valid, error = validate_config(config)
    assert not is_valid, "Should fail without name"
    assert "name" in error.lower(), f"Error should mention name: {error}"
    print("✓ test_validate_config_missing_name passed")


def test_validate_config_missing_sources():
    """Test that config without sources fails."""
    config = {
        "decision": {
            "name": "test",
            "cases": []
        }
    }

    is_valid, error = validate_config(config)
    assert not is_valid, "Should fail without sources"
    assert "sources" in error.lower(), f"Error should mention sources: {error}"
    print("✓ test_validate_config_missing_sources passed")


def test_validate_config_empty_cases():
    """Test that config with empty cases fails."""
    config = {
        "decision": {
            "name": "test",
            "sources": ["test.log"],
            "cases": []
        }
    }

    is_valid, error = validate_config(config)
    assert not is_valid, "Should fail with empty cases"
    print("✓ test_validate_config_empty_cases passed")


def test_validate_config_invalid_fallback():
    """Test that invalid fallback rule fails."""
    config = {
        "decision": {
            "name": "test",
            "sources": ["test.log"],
            "on_no_match": "invalid",
            "cases": [
                {
                    "name": "case-1",
                    "if": "Something",
                    "then": {"run": {"continue": {}}}
                }
            ]
        }
    }

    is_valid, error = validate_config(config)
    assert not is_valid, "Should fail with invalid fallback"
    assert "on_no_match" in error, f"Error should mention fallback: {error}"
    print("✓ test_validate_config_invalid_fallback passed")


def test_resolve_case_single_match():
    """Test case resolution with single match."""
    llm_result = {
        "matched_cases": [
            {"name": "case-1", "matched": True, "reason": "Match"}
        ],
        "selected_case": "case-1",
        "reason": "Selected"
    }
    config = {"decision": {}}

    selected, reason = resolve_case(llm_result, config, is_offline=False)
    assert selected == "case-1", f"Should select case-1, got {selected}"
    print("✓ test_resolve_case_single_match passed")


def test_resolve_case_no_match_block():
    """Test case resolution with no match and block fallback."""
    llm_result = {
        "matched_cases": [],
        "selected_case": None,
        "reason": "No matches"
    }
    config = {"decision": {"on_no_match": "block"}}

    selected, reason = resolve_case(llm_result, config, is_offline=False)
    assert selected is None, f"Should return None on no match, got {selected}"
    assert "block" in reason.lower(), f"Reason should mention block: {reason}"
    print("✓ test_resolve_case_no_match_block passed")


def test_resolve_case_multiple_matches():
    """Test case resolution with multiple matches."""
    llm_result = {
        "matched_cases": [
            {"name": "case-1", "matched": True, "reason": "Match"},
            {"name": "case-2", "matched": True, "reason": "Match"}
        ],
        "selected_case": None,
        "reason": "Ambiguous"
    }
    config = {"decision": {"on_multiple_matches": "block"}}

    selected, reason = resolve_case(llm_result, config, is_offline=False)
    assert selected is None, f"Should return None on multiple matches, got {selected}"
    assert "multiple" in reason.lower(), f"Reason should mention multiple: {reason}"
    print("✓ test_resolve_case_multiple_matches passed")


def test_extract_action_continue():
    """Test action extraction for continue type."""
    config = {
        "decision": {
            "cases": [
                {
                    "name": "proceed",
                    "if": "All good",
                    "then": {"run": {"continue": {}}}
                }
            ]
        }
    }

    action = extract_declared_action("proceed", config)
    assert action["type"] == "continue", f"Should be continue, got {action['type']}"
    print("✓ test_extract_action_continue passed")


def test_extract_action_exit():
    """Test action extraction for exit type."""
    config = {
        "decision": {
            "cases": [
                {
                    "name": "fail",
                    "if": "Something broke",
                    "then": {
                        "run": {
                            "exit": {
                                "code": 1,
                                "message": "Failed"
                            }
                        }
                    }
                }
            ]
        }
    }

    action = extract_declared_action("fail", config)
    assert action["type"] == "exit", f"Should be exit, got {action['type']}"
    assert action["exit"]["code"] == 1, "Exit code should be 1"
    print("✓ test_extract_action_exit passed")


def test_extract_action_claudecode():
    """Test action extraction for claudecode type."""
    config = {
        "decision": {
            "cases": [
                {
                    "name": "auto-fix",
                    "if": "Typo found",
                    "then": {
                        "run": {
                            "claudecode": {
                                "prompt": "Fix the typo",
                                "allowed_tools": ["Edit"],
                                "max_turns": 3
                            }
                        }
                    }
                }
            ]
        }
    }

    action = extract_declared_action("auto-fix", config)
    assert action["type"] == "claudecode", f"Should be claudecode, got {action['type']}"
    assert action["claudecode"]["prompt"] == "Fix the typo", "Prompt should match"
    assert action["claudecode"]["max_turns"] == 3, "Max turns should be 3"
    print("✓ test_extract_action_claudecode passed")


def test_extract_action_no_match_blocks():
    """Test action extraction with no match defaults to block."""
    config = {"decision": {"on_no_match": "block"}}

    action = extract_declared_action(None, config)
    assert action["type"] == "exit", "Should default to exit"
    assert action["exit"]["code"] == 1, "Exit code should be 1"
    print("✓ test_extract_action_no_match_blocks passed")


def test_extract_action_no_match_allows():
    """Test action extraction with no match allows."""
    config = {"decision": {"on_no_match": "allow"}}

    action = extract_declared_action(None, config)
    assert action["type"] == "continue", "Should allow continuation"
    print("✓ test_extract_action_no_match_allows passed")


def test_strip_json_fence():
    """Test JSON fence stripping."""
    # With fence
    text_with_fence = '```json\n{"key": "value"}\n```'
    result = strip_json_fence(text_with_fence)
    assert result == '{"key": "value"}', f"Should strip fence: {result}"

    # Without fence
    text_no_fence = '{"key": "value"}'
    result = strip_json_fence(text_no_fence)
    assert result == '{"key": "value"}', f"Should not modify: {result}"

    print("✓ test_strip_json_fence passed")


def test_collect_evidence_empty_sources():
    """Test evidence collection with non-existent sources."""
    with tempfile.TemporaryDirectory() as tmpdir:
        evidence = collect_evidence(["nonexistent.txt"], tmpdir)
        assert isinstance(evidence, list), "Should return list"
        assert len(evidence) == 0, "Should be empty for non-existent files"
    print("✓ test_collect_evidence_empty_sources passed")


def test_collect_evidence_real_file():
    """Test evidence collection with real file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a test file
        test_file = Path(tmpdir) / "test.txt"
        test_file.write_text("Hello, world!")

        evidence = collect_evidence(["test.txt"], tmpdir)
        assert len(evidence) == 1, "Should collect one file"
        assert evidence[0]["excerpt"] == "Hello, world!", "Should contain file content"
        print("✓ test_collect_evidence_real_file passed")


if __name__ == "__main__":
    print("\n--- Running smoke tests ---\n")

    # Run all tests
    test_validate_config_valid()
    test_validate_config_missing_name()
    test_validate_config_missing_sources()
    test_validate_config_empty_cases()
    test_validate_config_invalid_fallback()

    test_resolve_case_single_match()
    test_resolve_case_no_match_block()
    test_resolve_case_multiple_matches()

    test_extract_action_continue()
    test_extract_action_exit()
    test_extract_action_claudecode()
    test_extract_action_no_match_blocks()
    test_extract_action_no_match_allows()

    test_strip_json_fence()

    test_collect_evidence_empty_sources()
    test_collect_evidence_real_file()

    print("\n✅ All smoke tests passed!\n")
