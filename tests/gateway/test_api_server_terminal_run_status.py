"""Cancelled API runs always carry a reasoned error, never the wait sentinel."""

from gateway.platforms.api_server_runs import terminal_run_status

SENTINEL = "Operation interrupted: waiting for model response (1.2s elapsed)."
SYSTEM_LINE = "Operation interrupted: system stop (gateway shutdown)."
UNKNOWN_LINE = "Operation interrupted: the turn stopped before a reason was recorded."


def _interrupted_result(**overrides):
    return {
        "interrupted": True,
        "completed": False,
        "final_response": SENTINEL,
        "error": SENTINEL,
        "turn_exit_reason": "interrupted_by_system(gateway_shutdown)",
        "tool_interrupt_reason": "gateway shutdown",
        **overrides,
    }


def test_sentinel_result_is_reasoned_and_has_no_interrupt_reason_field():
    status, fields = terminal_run_status(_interrupted_result())
    assert status == "cancelled"
    assert fields["error"] == SYSTEM_LINE
    assert "interrupt_reason" not in fields
    assert "waiting for model response" not in str(fields)


def test_empty_final_with_sentinel_error_is_reasoned():
    status, fields = terminal_run_status(_interrupted_result(final_response=""))
    assert status == "cancelled"
    assert fields["error"] == SYSTEM_LINE
    assert "interrupt_reason" not in fields


def test_unknown_reason_uses_canonical_line():
    status, fields = terminal_run_status({"interrupted": True, "completed": False})
    assert status == "cancelled"
    assert fields["error"] == UNKNOWN_LINE
