#!/usr/bin/env python3
"""
Standalone test for InterruptHandler - no pytest required.
Run this directly: python test_interrupt_standalone.py
"""

from livekit.agents.interrupt_handler import InterruptHandler


def test_filler_ignored_while_agent_speaking():
    h = InterruptHandler()
    result = h.should_interrupt("uh", confidence=0.9, agent_speaking=True)
    assert result is False, f"Expected False, got {result}"
    print("✓ test_filler_ignored_while_agent_speaking PASSED")


def test_command_interrupts_while_agent_speaking():
    h = InterruptHandler()
    result = h.should_interrupt("stop please", confidence=0.9, agent_speaking=True)
    assert result is True, f"Expected True, got {result}"
    print("✓ test_command_interrupts_while_agent_speaking PASSED")


def test_mixed_filler_and_command_interrupts():
    h = InterruptHandler()
    result = h.should_interrupt("umm okay stop", confidence=0.9, agent_speaking=True)
    assert result is True, f"Expected True, got {result}"
    print("✓ test_mixed_filler_and_command_interrupts PASSED")


def test_filler_treated_as_speech_when_agent_silent():
    h = InterruptHandler()
    result = h.should_interrupt("umm", confidence=0.9, agent_speaking=False)
    assert result is True, f"Expected True, got {result}"
    print("✓ test_filler_treated_as_speech_when_agent_silent PASSED")


def test_low_confidence_ignored_while_agent_speaking():
    h = InterruptHandler()
    result = h.should_interrupt("hmm yeah", confidence=0.3, agent_speaking=True)
    assert result is False, f"Expected False, got {result}"
    print("✓ test_low_confidence_ignored_while_agent_speaking PASSED")


if __name__ == "__main__":
    print("Running InterruptHandler tests...\n")
    
    try:
        test_filler_ignored_while_agent_speaking()
        test_command_interrupts_while_agent_speaking()
        test_mixed_filler_and_command_interrupts()
        test_filler_treated_as_speech_when_agent_silent()
        test_low_confidence_ignored_while_agent_speaking()
        
        print("\n" + "="*50)
        print("All 5 tests PASSED ✓")
        print("="*50)
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        exit(1)
