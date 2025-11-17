"""
Example: Multi-Language Interrupt Handler Demo

This script demonstrates the multi-language filler detection capabilities
of the LiveKit Agents interrupt handler with Hindi + English support.
"""

import json
import sys
import os

# Add path for local development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "livekit-agents"))

from livekit.agents.interrupt_handler import InterruptHandler
from livekit.agents.multi_lang_filler_loader import MultiLangFillerLoader


def demo_basic_usage():
    """Demonstrate basic multi-language usage."""
    print("="*70)
    print("DEMO 1: Basic Multi-Language Usage (English + Hindi)")
    print("="*70)
    
    handler = InterruptHandler(use_multi_lang=True)
    
    test_cases = [
        ("haan", True, 0.9, "Hindi filler"),
        ("umm haan", True, 0.9, "Mixed English+Hindi filler"),
        ("haan wait", True, 0.9, "Hindi filler + English command"),
        ("umm rukko", True, 0.9, "English filler + Hindi command"),
        ("accha", True, 0.9, "Hindi acknowledgment filler"),
        ("stop", True, 0.9, "English command"),
    ]
    
    for transcript, agent_speaking, confidence, description in test_cases:
        result = handler.should_interrupt(transcript, confidence, agent_speaking)
        action = "INTERRUPT" if result else "IGNORE"
        print(f"  [{action:9}] '{transcript:20}' - {description}")
    
    print()


def demo_custom_languages():
    """Demonstrate adding custom languages."""
    print("="*70)
    print("DEMO 2: Custom Language Configuration (+ Spanish)")
    print("="*70)
    
    custom_config = json.dumps({
        "english": ["uh", "umm", "hmm"],
        "hindi": ["haan", "accha", "arey"],
        "spanish": ["pues", "este", "bueno"]
    })
    
    loader = MultiLangFillerLoader(custom_config)
    handler = InterruptHandler(use_multi_lang=True, multi_lang_loader=loader)
    
    print(f"  Supported languages: {handler.get_supported_languages()}\n")
    
    test_cases = [
        ("pues", True, 0.9, "Spanish filler"),
        ("este umm", True, 0.9, "Mixed Spanish+English"),
        ("pues stop", True, 0.9, "Spanish filler + command"),
        ("bueno haan", True, 0.9, "Spanish+Hindi mixed"),
    ]
    
    for transcript, agent_speaking, confidence, description in test_cases:
        result = handler.should_interrupt(transcript, confidence, agent_speaking)
        action = "INTERRUPT" if result else "IGNORE"
        print(f"  [{action:9}] '{transcript:20}' - {description}")
    
    print()


def demo_dynamic_updates():
    """Demonstrate dynamic language addition/removal."""
    print("="*70)
    print("DEMO 3: Dynamic Language Updates at Runtime")
    print("="*70)
    
    handler = InterruptHandler(use_multi_lang=True)
    
    print(f"  Initial languages: {handler.get_supported_languages()}")
    
    # Add French
    handler.add_language_fillers("french", ["euh", "ben", "alors", "quoi"])
    print(f"  After adding French: {handler.get_supported_languages()}")
    
    result = handler.should_interrupt("euh", confidence=0.9, agent_speaking=True)
    print(f"  French filler 'euh' -> {'IGNORED' if not result else 'INTERRUPTED'}")
    
    # Remove Hindi
    handler.remove_language("hindi")
    print(f"  After removing Hindi: {handler.get_supported_languages()}")
    
    # Now Hindi fillers will NOT be recognized (treated as regular speech)
    result = handler.should_interrupt("haan", confidence=0.9, agent_speaking=True)
    print(f"  Hindi 'haan' (after removal) -> {'IGNORED' if not result else 'INTERRUPTED'}")
    
    print()


def demo_real_world_scenarios():
    """Demonstrate realistic conversation scenarios."""
    print("="*70)
    print("DEMO 4: Real-World Conversation Scenarios")
    print("="*70)
    
    handler = InterruptHandler(use_multi_lang=True)
    
    scenarios = [
        {
            "name": "User listening attentively",
            "cases": [
                ("hmm", True, 0.9),
                ("haan", True, 0.9),
                ("accha", True, 0.9),
            ]
        },
        {
            "name": "User wants to interrupt",
            "cases": [
                ("wait", True, 0.9),
                ("stop please", True, 0.9),
                ("rukko", True, 0.9),
                ("no wait", True, 0.9),
            ]
        },
        {
            "name": "Mixed reactions",
            "cases": [
                ("umm okay", True, 0.9),
                ("haan but wait", True, 0.9),
                ("accha stop", True, 0.9),
            ]
        },
        {
            "name": "Agent silent (all accepted)",
            "cases": [
                ("umm", False, 0.9),
                ("haan", False, 0.9),
                ("hello", False, 0.9),
            ]
        },
    ]
    
    for scenario in scenarios:
        print(f"\n  Scenario: {scenario['name']}")
        for transcript, agent_speaking, confidence in scenario['cases']:
            result = handler.should_interrupt(transcript, confidence, agent_speaking)
            action = "INTERRUPT" if result else "IGNORE"
            state = "speaking" if agent_speaking else "silent"
            print(f"    [{action:9}] '{transcript:20}' (agent {state})")
    
    print()


def demo_confidence_threshold():
    """Demonstrate confidence threshold behavior."""
    print("="*70)
    print("DEMO 5: Confidence Threshold Handling")
    print("="*70)
    
    handler = InterruptHandler(use_multi_lang=True, confidence_threshold=0.65)
    
    transcript = "umm haan"
    
    print(f"  Testing: '{transcript}' (mixed filler) while agent speaking")
    print(f"  Confidence threshold: {handler.confidence_threshold}\n")
    
    confidence_levels = [0.3, 0.5, 0.65, 0.8, 0.95]
    
    for conf in confidence_levels:
        result = handler.should_interrupt(transcript, conf, agent_speaking=True)
        action = "INTERRUPT" if result else "IGNORE"
        print(f"    Confidence {conf:.2f} -> [{action}]")
    
    print()


def main():
    """Run all demos."""
    print("\n" + "="*70)
    print("Multi-Language Interrupt Handler - Interactive Demo")
    print("LiveKit Agents Framework")
    print("="*70 + "\n")
    
    try:
        demo_basic_usage()
        demo_custom_languages()
        demo_dynamic_updates()
        demo_real_world_scenarios()
        demo_confidence_threshold()
        
        print("="*70)
        print("All demos completed successfully!")
        print("="*70)
        print("\nTo use in your agent:")
        print("  from livekit.agents.interrupt_handler import InterruptHandler")
        print("  handler = InterruptHandler(use_multi_lang=True)")
        print("\nTo configure via environment:")
        print("  $env:MULTI_LANG_IGNORED_WORDS_JSON = '{\"english\": [...], \"hindi\": [...]}'")
        print()
        
    except Exception as e:
        print(f"\nError running demos: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
