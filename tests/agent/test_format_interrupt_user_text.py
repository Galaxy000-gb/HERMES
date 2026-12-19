"""User-visible interrupt reasons must never be the bare placeholder or the wait sentinel."""

from agent.interrupt_control import (
    BARE_INTERRUPT_PLACEHOLDER,
    INTERRUPT_UNKNOWN_REASON_TEXT,
    ensure_interrupt_final_response,
    ensure_interrupt_result_text,
    format_interrupt_user_text,
    humanize_reason_code,
    interrupt_reason_phrase,
    interrupted_turn_result,
    is_bare_interrupt_text,
    is_interrupt_waiting_sentinel,
)

SENTINEL = "Operation interrupted: waiting for model response (1.2s elapsed)."
UNKNOWN_LINE = "Operation interrupted: the turn stopped before a reason was recorded."


def test_bare_placeholder_detected():
    assert is_bare_interrupt_text(None)
    assert is_bare_interrupt_text("")
    assert is_bare_interrupt_text(BARE_INTERRUPT_PLACEHOLDER)
    assert is_bare_interrupt_text("Operation interrupted")
    assert not is_bare_interrupt_text("Operation interrupted: stopped by user.")
    assert not is_bare_interrupt_text("partial answer already streamed")


def test_waiting_sentinel_is_bare_metadata():
    assert is_interrupt_waiting_sentinel(SENTINEL)
    assert is_interrupt_waiting_sentinel(
        "Operation interrupted: waiting for model response (0.1s elapsed)."
    )
    assert is_bare_interrupt_text(SENTINEL)
    # A reasoned line written with the same prefix is NOT the sentinel.
    assert not is_interrupt_waiting_sentinel("Operation interrupted: stopped by user.")
    assert not is_bare_interrupt_text("Operation interrupted: stopped by user.")


def test_waiting_sentinel_is_replaced_with_system_reason():
    text = format_interrupt_user_text(
        final_response=SENTINEL,
        tool_reason="gateway shutdown",
        turn_exit_reason="interrupted_by_system(gateway_shutdown)",
    )
    assert text == "Operation interrupted: system stop (gateway shutdown)."


def test_waiting_sentinel_is_replaced_with_user_reason():
    text = format_interrupt_user_text(
        final_response=SENTINEL,
        turn_exit_reason="interrupted_by_user",
    )
    assert text == "Operation interrupted: stopped by user."


def test_waiting_sentinel_without_inputs_uses_canonical_unknown():
    assert format_interrupt_user_text(final_response=SENTINEL) == UNKNOWN_LINE


def test_unknown_fallback_never_leaks_session_id_or_log():
    text = format_interrupt_user_text(session_id="sess-abc")
    assert text == UNKNOWN_LINE
    assert "sess-abc" not in text
    assert "agent.log" not in text
    assert "unknown cause" not in text


def test_format_prefers_existing_reasoned_response():
    existing = "Operation interrupted: user interrupt."
    assert format_interrupt_user_text(final_response=existing) == existing


def test_format_uses_tool_reason_and_exit_reason():
    text = format_interrupt_user_text(
        tool_reason="terminal batch timeout",
        turn_exit_reason="interrupted_by_system(terminal_batch_timeout)",
    )
    assert text == "Operation interrupted: system stop (terminal batch timeout)."


def test_format_user_stop_reads_as_user_stop():
    text = format_interrupt_user_text(
        tool_reason="explicit stop requested",
        turn_exit_reason="interrupted_by_user",
    )
    assert text == "Operation interrupted: explicit stop requested."


def test_interrupt_reason_phrase_classifies_user_vs_system():
    assert interrupt_reason_phrase("explicit stop requested") == "explicit stop requested"
    assert interrupt_reason_phrase("user interrupt") == "user interrupt"
    assert interrupt_reason_phrase("gateway_shutdown") == "system stop (gateway shutdown)"
    assert interrupt_reason_phrase(None) is None


def test_humanize_reason_code_shared_snake_case():
    assert humanize_reason_code("sse_client_disconnected") == "sse client disconnected"
    assert humanize_reason_code(None) is None
    assert humanize_reason_code("") is None


def test_ensure_interrupt_final_response_fills_empty():
    class _Agent:
        _tool_interrupt_reason = "explicit stop requested"
        _interrupt_message = None
        session_id = "s1"

    out = ensure_interrupt_final_response(_Agent(), "", turn_exit_reason="interrupted_by_user")
    assert out == "Operation interrupted: explicit stop requested."


def test_ensure_keeps_partial_assistant_prose():
    class _Agent:
        _tool_interrupt_reason = "explicit stop requested"
        _interrupt_message = None
        session_id = "s1"

    partial = "Here is what I found before stop."
    assert ensure_interrupt_final_response(_Agent(), partial) == partial


def test_ensure_interrupt_result_text_uses_result_attribution():
    result = {
        "interrupted": True,
        "final_response": "",
        "error": SENTINEL,
        "turn_exit_reason": "interrupted_by_system(gateway_shutdown)",
        "tool_interrupt_reason": "gateway shutdown",
    }
    assert ensure_interrupt_result_text(result) == "Operation interrupted: system stop (gateway shutdown)."
    assert ensure_interrupt_result_text(result, final_response=SENTINEL) == (
        "Operation interrupted: system stop (gateway shutdown)."
    )


def test_interrupted_turn_result_replaces_sentinel():
    result = interrupted_turn_result(
        SENTINEL, [], 0, "interrupted_by_system(gateway_shutdown)", "gateway shutdown"
    )
    assert result["final_response"] == "Operation interrupted: system stop (gateway shutdown)."
    assert result["turn_exit_reason"] == "interrupted_by_system(gateway_shutdown)"
    assert result["tool_interrupt_reason"] == "gateway shutdown"


def test_interrupted_turn_result_keeps_reasoned_text():
    result = interrupted_turn_result(
        "Operation interrupted: retrying API call after error (retry 1/3).",
        [], 1, "interrupted_by_user", "explicit stop requested",
    )
    assert result["final_response"] == "Operation interrupted: retrying API call after error (retry 1/3)."
