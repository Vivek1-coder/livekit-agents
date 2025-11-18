"""
Console-Based Filler Detection Test

A simple script to manually test filler detection without needing
a full LiveKit server setup. You type transcripts and see the results.

Usage:
    python test_filler_console.py
"""

import logging
import sys
import os

# Add the livekit-agents package to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "livekit-agents"))

from livekit.agents.interrupt_handler import InterruptHandler

# Configure colorful logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def print_header():
    """Print the test header."""
    print("\n" + "=" * 80)
    print("FILLER DETECTION - INTERACTIVE CONSOLE TEST")
    print("=" * 80)
    print("\nThis tool lets you test the filler detection logic interactively.")
    print("\nYou'll input transcripts and see whether they would:")
    print("  - Be IGNORED as filler (when agent is speaking)")
    print("  - INTERRUPT the agent (real speech)")
    print("  - Be ACCEPTED (when agent is silent)")
    print("\n" + "=" * 80)
    print()


def print_help():
    """Print help information."""
    print("\nCOMMANDS:")
    print("  Type a transcript to test (e.g., 'umm', 'stop', 'hello there')")
    print("  'help' - Show this help")
    print("  'config' - Show current configuration")
    print("  'add <lang> <words>' - Add filler words for a language")
    print("  'remove <lang>' - Remove a language")
    print("  'threshold <value>' - Change confidence threshold")
    print("  'quit' or 'exit' - Exit the program")
    print()


def print_config(handler: InterruptHandler):
    """Print current configuration."""
    print("\nCURRENT CONFIGURATION:")
    print(f"  Multi-language mode: {handler.use_multi_lang}")
    print(f"  Confidence threshold: {handler.confidence_threshold}")
    
    if handler.use_multi_lang and handler.multi_lang_loader:
        print(f"  Supported languages: {handler.get_supported_languages()}")
        print("\n  Filler words by language:")
        for lang in handler.get_supported_languages():
            fillers = handler.multi_lang_loader.get_fillers_by_language(lang)
            print(f"    {lang}: {sorted(list(fillers))[:10]}{'...' if len(fillers) > 10 else ''}")
    else:
        print(f"  Legacy ignored words: {sorted(list(handler.ignored_words))}")
    
    print(f"\n  Command words (always interrupt): {sorted(list(handler.command_words))}")
    print()


def test_transcript(handler: InterruptHandler, transcript: str, confidence: float, agent_speaking: bool):
    """Test a transcript and show the result."""
    result = handler.should_interrupt(transcript, confidence, agent_speaking)
    
    # Colorful output
    if agent_speaking:
        if result:
            status = "INTERRUPT"
            emoji = "🔴"
            description = "Agent was INTERRUPTED (real speech detected)"
        else:
            status = "IGNORE"
            emoji = "🟢"
            description = "Filler IGNORED (agent continues speaking)"
    else:
        status = "ACCEPT"
        emoji = "🔵"
        description = "Speech ACCEPTED (agent was silent)"
    
    print(f"\n{emoji} {status:10} | '{transcript}'")
    print(f"             | Agent: {'Speaking' if agent_speaking else 'Silent'} | Confidence: {confidence:.2f}")
    print(f"             | Result: {description}")


def interactive_mode():
    """Run interactive testing mode."""
    print_header()
    
    # Initialize handler
    handler = InterruptHandler(use_multi_lang=True)
    
    print("Initialized handler with multi-language support (English + Hindi)")
    print_config(handler)
    print_help()
    
    # Test scenarios
    print("\nTEST SCENARIOS:")
    print("  Scenario 1: Agent is speaking")
    agent_speaking = True
    confidence = 0.9
    
    while True:
        try:
            print("\n" + "-" * 80)
            user_input = input("\nEnter transcript (or command): ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nExiting. Goodbye!")
                break
            
            elif user_input.lower() == 'help':
                print_help()
                continue
            
            elif user_input.lower() == 'config':
                print_config(handler)
                continue
            
            elif user_input.lower().startswith('add '):
                parts = user_input.split(maxsplit=2)
                if len(parts) >= 3:
                    lang = parts[1]
                    words = [w.strip() for w in parts[2].split(',')]
                    handler.add_language_fillers(lang, words)
                    print(f"\n✓ Added {len(words)} filler words for '{lang}'")
                    print_config(handler)
                else:
                    print("\n✗ Usage: add <language> <word1,word2,word3>")
                continue
            
            elif user_input.lower().startswith('remove '):
                lang = user_input.split(maxsplit=1)[1]
                if handler.remove_language(lang):
                    print(f"\n✓ Removed language '{lang}'")
                    print_config(handler)
                else:
                    print(f"\n✗ Language '{lang}' not found")
                continue
            
            elif user_input.lower().startswith('threshold '):
                try:
                    new_threshold = float(user_input.split(maxsplit=1)[1])
                    handler.update_confidence_threshold(new_threshold)
                    print(f"\n✓ Updated confidence threshold to {new_threshold}")
                except ValueError:
                    print("\n✗ Invalid threshold value. Use a number between 0 and 1.")
                continue
            
            elif user_input.lower().startswith('scenario '):
                scenario = user_input.split(maxsplit=1)[1].lower()
                if 'speaking' in scenario or '1' in scenario:
                    agent_speaking = True
                    print("\n✓ Scenario: Agent is SPEAKING")
                elif 'silent' in scenario or '2' in scenario:
                    agent_speaking = False
                    print("\n✓ Scenario: Agent is SILENT")
                continue
            
            elif user_input.lower().startswith('confidence '):
                try:
                    confidence = float(user_input.split(maxsplit=1)[1])
                    print(f"\n✓ Set confidence to {confidence}")
                except ValueError:
                    print("\n✗ Invalid confidence value. Use a number between 0 and 1.")
                continue
            
            # Test the transcript
            test_transcript(handler, user_input, confidence, agent_speaking)
            
        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting...")
            break
        except Exception as e:
            print(f"\n✗ Error: {e}")
            import traceback
            traceback.print_exc()


def demo_mode():
    """Run automated demo mode."""
    print_header()
    
    handler = InterruptHandler(use_multi_lang=True)
    print("Running automated demo...\n")
    
    test_cases = [
        # (transcript, confidence, agent_speaking, description)
        ("umm", 0.9, True, "English filler while agent speaks"),
        ("haan", 0.9, True, "Hindi filler while agent speaks"),
        ("haa", 0.9, True, "Hindi filler while agent speaks"),
        ("umm haan", 0.9, True, "Mixed filler while agent speaks"),
        ("stop", 0.9, True, "Command word while agent speaks"),
        ("ok", 0.9, True, "Command word while agent speaks"),
        ("wait please", 0.9, True, "Command words while agent speaks"),
        ("rukko", 0.9, True, "Hindi command while agent speaks"),
        ("hello there", 0.9, True, "Real speech while agent speaks"),
        ("umm hello", 0.9, True, "Mixed filler + speech while agent speaks"),
        ("haan wait", 0.9, True, "Hindi filler + command while agent speaks"),
        ("umm", 0.9, False, "Filler while agent silent"),
        ("haan", 0.9, False, "Hindi filler while agent silent"),
        ("hello", 0.9, False, "Real speech while agent silent"),
        ("umm haan", 0.3, True, "Low confidence filler while agent speaks"),
        ("hello there", 0.3, True, "Low confidence speech while agent speaks"),
    ]
    
    print("=" * 80)
    for transcript, confidence, agent_speaking, description in test_cases:
        print(f"\nTest: {description}")
        test_transcript(handler, transcript, confidence, agent_speaking)
        input("Press Enter to continue...")
    
    print("\n" + "=" * 80)
    print("Demo complete!")
    print("=" * 80)


def main():
    """Main entry point."""
    if len(sys.argv) > 1 and sys.argv[1] == '--demo':
        demo_mode()
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
