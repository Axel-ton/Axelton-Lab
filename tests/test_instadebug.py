from modules.instadebug import DiagnosticLevel, InstaDebug
import pytest


def test_report_and_filter_events():
    debug = InstaDebug()
    event = debug.report(service="c3", level=DiagnosticLevel.ERROR, message="compile failed")
    assert event.service == "c3"
    assert debug.events(service="c3") == (event,)
    assert debug.events(service="other") == ()


def test_health_is_unknown_until_first_event():
    debug = InstaDebug()
    assert debug.health("ghost").state == "UNKNOWN"
    debug.report(service="ghost", level=DiagnosticLevel.INFO, message="heartbeat")
    assert debug.health("ghost").state == "OBSERVED"


def test_latest_error_marks_service_failing():
    debug = InstaDebug()
    debug.report(service="bot", level=DiagnosticLevel.ERROR, message="timeout")
    assert debug.health("bot").state == "FAILING"
    debug.report(service="bot", level=DiagnosticLevel.INFO, message="recovered")
    assert debug.health("bot").state == "OBSERVED"


def test_event_buffer_is_bounded():
    debug = InstaDebug(max_events=2)
    for number in range(3):
        debug.report(service="svc", level=DiagnosticLevel.INFO, message=str(number))
    assert [event.message for event in debug.events()] == ["1", "2"]


def test_invalid_inputs_are_rejected():
    debug = InstaDebug()
    with pytest.raises(ValueError):
        debug.report(service=" ", level=DiagnosticLevel.INFO, message="x")
    with pytest.raises(ValueError):
        InstaDebug(max_events=0)
