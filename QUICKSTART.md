# Quick Start - Filler Detection

Get up and running in 2 minutes!

## ⚡ One-Command Setup (Recommended)

```powershell
# Run from repo root - installs everything and runs tests
.\setup_and_test.ps1
```

This script will:
1. Activate venv
2. Install pip
3. Install livekit-agents
4. Run all tests (18 total)
5. Show you what to do next

**That's it!** Skip to the "Next Steps" section below.

---

## 🚀 Manual Installation (1 minute)

```powershell
# 1. Go to repo root
cd e:\Desktop\livekit\livekit-agents

# 2. Activate venv
.\.venv\Scripts\Activate.ps1

# 3. Ensure pip is installed in venv
python -m ensurepip --upgrade

# 4. Install package
python -m pip install -e livekit-agents

# 5. Verify
python -c "from livekit.agents.interrupt_handler import InterruptHandler; print('✓ Ready!')"
```

## ✅ Run Tests (30 seconds)

```powershell
# Quick test (5 tests, no dependencies)
python test_interrupt_standalone.py

# Expected output:
# ✓ test_filler_ignored_while_agent_speaking PASSED
# ✓ test_command_interrupts_while_agent_speaking PASSED
# ✓ test_mixed_filler_and_command_interrupts PASSED
# ✓ test_filler_treated_as_speech_when_agent_silent PASSED
# ✓ test_low_confidence_ignored_while_agent_speaking PASSED
# All 5 tests PASSED ✓
```

## 🎮 Interactive Testing (1 minute)

```powershell
# Start console test
python test_filler_console.py

# Try typing:
# "umm" → see it ignored
# "stop" → see it interrupt
# "hello" → see it interrupt
# "help" → see all commands
```

## 📊 Full Test Suite (2 minutes)

```powershell
# Run all 13 multi-language tests
python test_multi_lang_interrupt.py

# Expected: 13/13 tests passed
```

## 💡 Quick Python Test

```powershell
python
```

```python
from livekit.agents.interrupt_handler import InterruptHandler

# Create handler
h = InterruptHandler(use_multi_lang=True)

# Test cases (transcript, confidence, agent_speaking)
print(h.should_interrupt("umm", 0.9, True))        # False (filler ignored)
print(h.should_interrupt("haan", 0.9, True))       # False (Hindi filler)
print(h.should_interrupt("stop", 0.9, True))       # True (command word)
print(h.should_interrupt("hello", 0.9, True))      # True (real speech)
print(h.should_interrupt("umm", 0.9, False))       # True (agent silent)

# Check supported languages
print(h.get_supported_languages())  # ['english', 'hindi']
```

## 🔧 Troubleshooting

### "ModuleNotFoundError: No module named 'livekit.agents'"

**Solution**:
```powershell
# Make sure you're in repo root
cd e:\Desktop\livekit\livekit-agents

# Activate venv
.\.venv\Scripts\Activate.ps1

# Ensure pip exists
python -m ensurepip --upgrade

# Install in editable mode (note the -e flag!)
python -m pip install -e livekit-agents
```

### Tests fail with import errors

**Solution**:
```powershell
# Install test dependencies
python -m pip install pytest pytest-asyncio jiwer tiktoken scipy
```

### Want to test with real voice?

See `REAL_WORLD_TESTING_GUIDE.md` for LiveKit server setup.

## 📚 Next Steps

- **Basic usage**: See `FILLER_AVOIDANCE_README.md`
- **Live testing**: See `REAL_WORLD_TESTING_GUIDE.md`
- **Implementation details**: See `MULTI_LANG_IMPLEMENTATION_SUMMARY.md`

## 🎯 What This Does

- **Ignores fillers** like "uh", "umm", "haan" when agent is speaking
- **Interrupts on commands** like "stop", "wait", "rukko"
- **Interrupts on real speech** like "hello", "tell me more"
- **Multi-language support**: English + Hindi (+ easily add more)
- **Dynamic configuration**: Add/remove languages at runtime

## ✨ Success Indicators

You're ready when:
- ✅ `python test_interrupt_standalone.py` shows 5/5 passed
- ✅ `python -c "from livekit.agents.interrupt_handler import InterruptHandler; print('OK')"` works
- ✅ Interactive console test responds to your inputs

**That's it! You're ready to go.** 🚀
