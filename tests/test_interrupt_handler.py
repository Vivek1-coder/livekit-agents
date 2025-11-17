import pytest
from livekit.agents.interrupt_handler import InterruptHandler


@pytest.mark.skip_autouse_fixtures
def test_filler_ignored_while_agent_speaking():
    h = InterruptHandler()
    assert h.should_interrupt("uh", confidence=0.9, agent_speaking=True) is False


@pytest.mark.skip_autouse_fixtures
def test_command_interrupts_while_agent_speaking():
    h = InterruptHandler()
    assert h.should_interrupt("stop please", confidence=0.9, agent_speaking=True) is True


@pytest.mark.skip_autouse_fixtures
def test_mixed_filler_and_command_interrupts():
    h = InterruptHandler()
    assert h.should_interrupt("umm okay stop", confidence=0.9, agent_speaking=True) is True


@pytest.mark.skip_autouse_fixtures
def test_filler_treated_as_speech_when_agent_silent():
    h = InterruptHandler()
    assert h.should_interrupt("umm", confidence=0.9, agent_speaking=False) is True


@pytest.mark.skip_autouse_fixtures
def test_low_confidence_ignored_while_agent_speaking():
    h = InterruptHandler()
    assert h.should_interrupt("hmm yeah", confidence=0.3, agent_speaking=True) is False
