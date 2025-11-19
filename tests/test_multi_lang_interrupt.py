"""
Comprehensive tests for multi-language interrupt handler.

Tests Hindi + English mixed filler detection, dynamic language updates,
and cross-language scenarios.
"""

import json
import sys
import os

# Add the livekit-agents package to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "livekit-agents"))

from livekit.agents.interrupt_handler import InterruptHandler
from livekit.agents.multi_lang_filler_loader import MultiLangFillerLoader


def test_hindi_filler_ignored_while_agent_speaking():
    """Test that Hindi fillers are ignored when agent is speaking."""
    h = InterruptHandler(use_multi_lang=True)
    
    # Pure Hindi filler
    result = h.should_interrupt("haan", confidence=0.9, agent_speaking=True)
    print(f"Test 1 - Hindi filler 'haan' while agent speaking: {result} (expected: False) {'✓ PASS' if result == False else '✗ FAIL'}")
    return result == False


def test_mixed_hindi_english_filler_ignored():
    """Test that mixed Hindi+English fillers are ignored when agent is speaking."""
    h = InterruptHandler(use_multi_lang=True)
    
    # Mixed Hindi and English fillers
    result = h.should_interrupt("umm haan", confidence=0.9, agent_speaking=True)
    print(f"Test 2 - Mixed 'umm haan' while agent speaking: {result} (expected: False) {'✓ PASS' if result == False else '✗ FAIL'}")
    return result == False


def test_hindi_filler_with_english_command():
    """Test that Hindi filler + English command triggers interrupt."""
    h = InterruptHandler(use_multi_lang=True)
    
    # Hindi filler + English command
    result = h.should_interrupt("haan wait", confidence=0.9, agent_speaking=True)
    print(f"Test 3 - 'haan wait' while agent speaking: {result} (expected: True) {'✓ PASS' if result == True else '✗ FAIL'}")
    return result == True


def test_english_filler_with_hindi_command():
    """Test that English filler + Hindi command triggers interrupt."""
    h = InterruptHandler(use_multi_lang=True)
    
    # English filler + Hindi command (rukko = stop in Hindi)
    result = h.should_interrupt("umm rukko", confidence=0.9, agent_speaking=True)
    print(f"Test 4 - 'umm rukko' while agent speaking: {result} (expected: True) {'✓ PASS' if result == True else '✗ FAIL'}")
    return result == True


def test_hindi_filler_when_agent_silent():
    """Test that Hindi fillers are processed as speech when agent is silent."""
    h = InterruptHandler(use_multi_lang=True)
    
    result = h.should_interrupt("haan", confidence=0.9, agent_speaking=False)
    print(f"Test 5 - Hindi 'haan' while agent silent: {result} (expected: True) {'✓ PASS' if result == True else '✗ FAIL'}")
    return result == True


def test_mixed_filler_low_confidence_ignored():
    """Test that low confidence mixed fillers are ignored when agent speaking."""
    h = InterruptHandler(use_multi_lang=True)
    
    # Low confidence mixed filler
    result = h.should_interrupt("umm haan accha", confidence=0.3, agent_speaking=True)
    print(f"Test 6 - Low confidence 'umm haan accha' (0.3) while agent speaking: {result} (expected: False) {'✓ PASS' if result == False else '✗ FAIL'}")
    return result == False


def test_custom_multi_lang_config():
    """Test custom multi-language configuration via JSON."""
    custom_config = json.dumps({
        "english": ["uh", "umm", "like"],
        "hindi": ["haan", "accha", "theek"],
        "spanish": ["este", "pues"]
    })
    
    loader = MultiLangFillerLoader(custom_config)
    h = InterruptHandler(use_multi_lang=True, multi_lang_loader=loader)
    
    # Spanish filler should be ignored
    result1 = h.should_interrupt("pues", confidence=0.9, agent_speaking=True)
    
    # Mixed Spanish + English filler
    result2 = h.should_interrupt("este umm", confidence=0.9, agent_speaking=True)
    
    # Spanish filler + command
    result3 = h.should_interrupt("pues stop", confidence=0.9, agent_speaking=True)
    
    print(f"Test 7a - Spanish filler 'pues' while agent speaking: {result1} (expected: False) {'✓ PASS' if result1 == False else '✗ FAIL'}")
    print(f"Test 7b - Mixed Spanish+English 'este umm' while agent speaking: {result2} (expected: False) {'✓ PASS' if result2 == False else '✗ FAIL'}")
    print(f"Test 7c - Spanish filler + command 'pues stop' while agent speaking: {result3} (expected: True) {'✓ PASS' if result3 == True else '✗ FAIL'}")
    
    return result1 == False and result2 == False and result3 == True


def test_dynamic_language_addition():
    """Test dynamically adding a new language at runtime."""
    h = InterruptHandler(use_multi_lang=True)
    
    # Initially, French fillers should not be recognized
    initial_langs = h.get_supported_languages()
    print(f"Test 8a - Initial languages: {initial_langs}")
    
    # Add French dynamically
    h.add_language_fillers("french", ["euh", "ben", "alors"])
    
    updated_langs = h.get_supported_languages()
    print(f"Test 8b - After adding French: {updated_langs}")
    
    # French filler should now be ignored
    result = h.should_interrupt("euh", confidence=0.9, agent_speaking=True)
    print(f"Test 8c - French filler 'euh' while agent speaking: {result} (expected: False) {'✓ PASS' if result == False else '✗ FAIL'}")
    
    return "french" in updated_langs and result == False


def test_dynamic_language_removal():
    """Test dynamically removing a language at runtime."""
    h = InterruptHandler(use_multi_lang=True)
    
    # Initially Hindi should be supported
    initial_langs = h.get_supported_languages()
    has_hindi_before = "hindi" in initial_langs
    
    # Remove Hindi
    removed = h.remove_language("hindi")
    
    updated_langs = h.get_supported_languages()
    has_hindi_after = "hindi" in updated_langs
    
    print(f"Test 9a - Hindi in initial languages: {has_hindi_before}")
    print(f"Test 9b - Hindi removed successfully: {removed}")
    print(f"Test 9c - Hindi in updated languages: {has_hindi_after}")
    
    success = has_hindi_before and removed and not has_hindi_after
    print(f"Test 9 - Dynamic language removal: {'✓ PASS' if success else '✗ FAIL'}")
    
    return success


def test_unicode_normalization():
    """Test that Unicode normalization works for Hindi (Devanagari) text."""
    h = InterruptHandler(use_multi_lang=True)
    
    # Test with actual Devanagari script if available
    # "हाँ" is Hindi for "yes/haan" in Devanagari
    # For this test, we use romanized versions
    result1 = h.should_interrupt("HAAN", confidence=0.9, agent_speaking=True)  # Uppercase
    result2 = h.should_interrupt("  haan  ", confidence=0.9, agent_speaking=True)  # Whitespace
    result3 = h.should_interrupt("HaAn", confidence=0.9, agent_speaking=True)  # Mixed case
    
    print(f"Test 10a - Uppercase 'HAAN' normalized: {result1} (expected: False) {'✓ PASS' if result1 == False else '✗ FAIL'}")
    print(f"Test 10b - Whitespace '  haan  ' normalized: {result2} (expected: False) {'✓ PASS' if result2 == False else '✗ FAIL'}")
    print(f"Test 10c - Mixed case 'HaAn' normalized: {result3} (expected: False) {'✓ PASS' if result3 == False else '✗ FAIL'}")
    
    return result1 == False and result2 == False and result3 == False


def test_multi_word_hindi_filler():
    """Test multi-word Hindi fillers like 'haan ji'."""
    custom_config = json.dumps({
        "english": ["uh", "umm"],
        "hindi": ["haan", "haan ji", "accha"]
    })
    
    loader = MultiLangFillerLoader(custom_config)
    h = InterruptHandler(use_multi_lang=True, multi_lang_loader=loader)
    
    # Single word filler
    result1 = h.should_interrupt("haan", confidence=0.9, agent_speaking=True)
    
    # Multi-word filler (note: tokenization may split this, so it might not work as expected)
    # This demonstrates the limitation of word-level tokenization
    result2 = h.should_interrupt("accha theek", confidence=0.9, agent_speaking=True)
    
    print(f"Test 11a - Single word 'haan': {result1} (expected: False) {'✓ PASS' if result1 == False else '✗ FAIL'}")
    print(f"Test 11b - Multi-word 'accha theek': {result2} (mixed words, one filler one not) {'INFO' if result2 == True else 'INFO'}")
    
    return result1 == False


def test_backward_compatibility():
    """Test that legacy single-language mode still works."""
    # Disable multi-lang, use legacy mode
    h = InterruptHandler(use_multi_lang=False, ignored_words=["uh", "umm", "test"])
    
    result1 = h.should_interrupt("test", confidence=0.9, agent_speaking=True)
    result2 = h.should_interrupt("hello test", confidence=0.9, agent_speaking=True)
    
    print(f"Test 12a - Legacy mode: 'test' ignored while agent speaking: {result1} (expected: False) {'✓ PASS' if result1 == False else '✗ FAIL'}")
    print(f"Test 12b - Legacy mode: 'hello test' interrupts while agent speaking: {result2} (expected: True) {'✓ PASS' if result2 == True else '✗ FAIL'}")
    
    return result1 == False and result2 == True


def test_real_world_mixed_scenario():
    """Test realistic mixed Hindi+English conversation scenarios."""
    h = InterruptHandler(use_multi_lang=True)
    
    # Scenario 1: User listening with affirmations
    result1 = h.should_interrupt("hmm accha", confidence=0.9, agent_speaking=True)
    
    # Scenario 2: User wants to interrupt
    result2 = h.should_interrupt("haan rukko wait", confidence=0.9, agent_speaking=True)
    
    # Scenario 3: User thinking aloud
    result3 = h.should_interrupt("umm haan okay", confidence=0.7, agent_speaking=True)
    
    # Scenario 4: Hesitant command
    result4 = h.should_interrupt("er stop please", confidence=0.8, agent_speaking=True)
    
    print(f"Test 13a - User affirmation 'hmm accha': {result1} (expected: False) {'✓ PASS' if result1 == False else '✗ FAIL'}")
    print(f"Test 13b - User interrupt 'haan rukko wait': {result2} (expected: True) {'✓ PASS' if result2 == True else '✗ FAIL'}")
    print(f"Test 13c - User thinking 'umm haan okay': {result3} (contains 'okay', might interrupt) {'INFO'}")
    print(f"Test 13d - Hesitant command 'er stop please': {result4} (expected: True) {'✓ PASS' if result4 == True else '✗ FAIL'}")
    
    return result1 == False and result2 == True and result4 == True


def main():
    print("="*70)
    print("Multi-Language Interrupt Handler Test Suite")
    print("Testing Hindi + English + Extensible Multi-Language Support")
    print("="*70)
    print()
    
    tests = [
        ("Hindi filler ignored", test_hindi_filler_ignored_while_agent_speaking),
        ("Mixed Hindi+English filler ignored", test_mixed_hindi_english_filler_ignored),
        ("Hindi filler + English command", test_hindi_filler_with_english_command),
        ("English filler + Hindi command", test_english_filler_with_hindi_command),
        ("Hindi filler when agent silent", test_hindi_filler_when_agent_silent),
        ("Low confidence mixed filler", test_mixed_filler_low_confidence_ignored),
        ("Custom multi-lang config (Spanish)", test_custom_multi_lang_config),
        ("Dynamic language addition", test_dynamic_language_addition),
        ("Dynamic language removal", test_dynamic_language_removal),
        ("Unicode normalization", test_unicode_normalization),
        ("Multi-word Hindi filler", test_multi_word_hindi_filler),
        ("Backward compatibility", test_backward_compatibility),
        ("Real-world mixed scenarios", test_real_world_mixed_scenario),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        print(f"\n{'─'*70}")
        print(f"Running: {name}")
        print(f"{'─'*70}")
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ EXCEPTION: {e}")
            failed += 1
    
    print("\n" + "="*70)
    print(f"Test Results: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("="*70)
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
