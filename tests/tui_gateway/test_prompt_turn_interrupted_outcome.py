"""TUI ``message.complete`` must carry a reasoned stop line, never the wait sentinel."""

from tui_gateway import server as srv

SENTINEL = "Operation interrupted: waiting for model response (1.2s elapsed)."
SYSTEM_LINE = "Operation interrupted: system stop (gateway shutdown)."
UNKNOWN_LINE = "Operation interrupted: the turn stopped before a reason was recorded."


def _system_result(**overrides):
    return {
        "interrupted": True,
        "final_response": SENTINEL,
        "error": SENTINEL,
        "turn_exit_reason": "interrupted_by_system(gateway_shutdown)",
        "tool_interrupt_reason": "gateway shutdown",
        **overrides,
    }


def test_turn_outcome_replaces_waiting_sentinel_with_system_reason():
    raw, status, _ = srv._turn_outcome(_system_result())
    assert raw == SYSTEM_LINE
    assert status == "interrupted"
    assert "waiting for model response" not in raw


def test_turn_outcome_replaces_sentinel_error_when_final_empty():
    raw, status, _ = srv._turn_outcome(_system_result(final_response=""))
    assert raw == SYSTEM_LINE
    assert status == "interrupted"


def test_turn_outcome_keeps_reasoned_final_text():
    existing = "Operation interrupted: user interrupt."
    raw, status, _ = srv._turn_outcome(
        _system_result(final_response=existing, error=existing)
    )
    assert raw == existing
    assert status == "interrupted"


def test_apply_complete_status_fields_unknown_uses_canonical_line():
    payload = {}
    raw = srv._apply_complete_status_fields(
        payload, "", "interrupted", None, False, None, {},
    )
    assert raw == UNKNOWN_LINE
    assert payload["error"] == UNKNOWN_LINE
    assert payload["text"] == UNKNOWN_LINE
