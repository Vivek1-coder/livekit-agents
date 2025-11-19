# Filler Detection System - Complete Guide

> **Multi-language filler-aware interruption handler for LiveKit voice agents**
> 
> Intelligently ignores filler words ("uh", "umm", "haan") while allowing real speech and commands to interrupt the agent.

---

## 🚀 Quick Start

### ⚡ One-Command Setup (Recommended)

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

**That's it!** Skip to [What This Does](#-what-this-does) or [Testing Options](#-testing-options).

---

### 🔧 Manual Installation (2 minutes)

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

---

### ✅ Quick Test (30 seconds)

```powershell
# Run unit tests (5 tests, no dependencies)
python tests/test_interrupt_standalone.py

# Expected output:
# ✓ test_filler_ignored_while_agent_speaking PASSED
# ✓ test_command_interrupts_while_agent_speaking PASSED
# ✓ test_mixed_filler_and_command_interrupts PASSED
# ✓ test_filler_treated_as_speech_when_agent_silent PASSED
# ✓ test_low_confidence_ignored_while_agent_speaking PASSED
# All 5 tests PASSED ✓
```

---

### 💡 Quick Python Test

```python
from livekit.agents.interrupt_handler import InterruptHandler

# Create handler with multi-language support
h = InterruptHandler(use_multi_lang=True)

# Test cases (transcript, confidence, agent_speaking)
print(h.should_interrupt("umm", 0.9, True))        # False (filler ignored)
print(h.should_interrupt("haan", 0.9, True))       # False (Hindi filler)
print(h.should_interrupt("stop", 0.9, True))       # True (command word)
print(h.should_interrupt("hello", 0.9, True))      # True (real speech)
print(h.should_interrupt("umm", 0.9, False))       # True (agent silent)

# Check supported languages
print(h.get_supported_languages())  # ['english', 'hindi']

# Add a new language dynamically
h.add_language_fillers("spanish", ["pues", "este", "bueno"])
print(h.should_interrupt("pues", 0.9, True))       # False (ignored)
```

---

## 🎯 What This Does

### Core Functionality

- **Ignores fillers** like "uh", "umm", "haan" when agent is speaking
- **Interrupts on commands** like "stop", "wait", "rukko" (always)
- **Interrupts on real speech** like "hello", "tell me more"
- **Multi-language support**: English + Hindi by default (+ easily add more)
- **Dynamic configuration**: Add/remove languages at runtime
- **Confidence filtering**: Ignores low-confidence transcripts when agent speaking
- **Backward compatible**: Works with existing single-language mode

### Supported Languages (Default)

#### English Fillers
`uh`, `umm`, `hmm`, `er`, `ah`, `uhh`, `um`, `mm`, `hm`

#### Hindi Fillers
`haan`, `hmm`, `arey`, `accha`, `uhh`, `mmm`, `haan ji`, `achha`, `theek`

#### Command Words (Always Interrupt)
- **English**: `stop`, `cancel`, `wait`, `no`, `please`
- **Hindi**: `rukko`, `ruk`, `ruko`

### How It Works

```
STT produces transcript + confidence
         ↓
AgentActivity determines agent_speaking state
         ↓
Call: should_interrupt(transcript, confidence, agent_speaking)
         ↓
InterruptHandler:
  1. Tokenize transcript (Unicode-aware)
  2. Check confidence threshold (if agent speaking)
  3. Check for command words → always interrupt
  4. Check if all tokens are fillers across ALL languages
     ↓
  If filler-only + agent speaking → return False (IGNORE)
  If contains meaningful words → return True (INTERRUPT)
  If agent silent → return True (ACCEPT as speech)
         ↓
AgentActivity commits or skips based on result
```

---

## 🧪 Testing Options

### Option 1: Unit Tests (Recommended - 30 seconds)

```powershell
python tests/test_interrupt_standalone.py
```

**Tests**: 5 core scenarios without external dependencies

**Expected Output**:
```
✓ test_filler_ignored_while_agent_speaking PASSED
✓ test_command_interrupts_while_agent_speaking PASSED
✓ test_mixed_filler_and_command_interrupts PASSED
✓ test_filler_treated_as_speech_when_agent_silent PASSED
✓ test_low_confidence_ignored_while_agent_speaking PASSED

All 5 tests PASSED ✓
```

---

### Option 2: Interactive Console Test (1 minute)

```powershell
python tests/test_filler_console.py
```

**What you can do**:
- Type `"umm"` → see it marked as IGNORE (when agent speaking)
- Type `"stop"` → see it marked as INTERRUPT
- Type `"hello"` → see it marked as INTERRUPT
- Type `"help"` → see all commands
- Type `"config"` → see current settings
- Type `"add spanish pues,este"` → add a language dynamically

**Example interaction**:
```
Enter transcript: umm
🟢 IGNORE     | 'umm'
             | Agent: Speaking | Confidence: 0.90
             | Result: Filler IGNORED (agent continues speaking)

Enter transcript: stop
🔴 INTERRUPT  | 'stop'
             | Agent: Speaking | Confidence: 0.90
             | Result: Agent was INTERRUPTED (real speech detected)
```

---

### Option 3: Automated Demo Mode

```powershell
python tests/test_filler_console.py --demo
```

Shows 14 pre-defined test cases with explanations.

---

### Option 4: Full Multi-Language Test Suite (2 minutes)

```powershell
python tests/test_multi_lang_interrupt.py
```

**Tests**: 13 comprehensive integration tests

**Covers**: 
- Hindi + English mixed fillers
- Dynamic language addition/removal
- Unicode normalization
- Backward compatibility
- Real-world scenarios

**Expected**: 13/13 tests passed

---

### Option 5: Live Agent Testing (Real Voice)

**Prerequisites**:
- LiveKit server (local or cloud)
- API keys: OpenAI (LLM/TTS), Deepgram (STT)
- Audio setup (microphone enabled)

**Setup**:

```powershell
# Set environment variables
$env:LIVEKIT_URL = "wss://your-project.livekit.cloud"
$env:LIVEKIT_API_KEY = "APIxxxxxxxxx"
$env:LIVEKIT_API_SECRET = "secretxxxxxxxxx"
$env:OPENAI_API_KEY = "sk-xxxxxxxxxx"
$env:DEEPGRAM_API_KEY = "xxxxxxxxxx"

# Optional: Configure fillers
$env:MULTI_LANG_IGNORED_WORDS_JSON = '{"english": ["uh", "umm"], "hindi": ["haan"]}'
$env:INTERRUPT_CONFIDENCE_THRESHOLD = "0.65"

# Install required plugins
python -m pip install livekit-plugins-deepgram livekit-plugins-openai livekit-plugins-silero

# Run test agent
python tests/test_agent_live.py dev
```

**What to test**:
1. Wait for agent to start speaking
2. Say "umm" → should be IGNORED
3. Say "stop" → should INTERRUPT
4. Say "hello" → should INTERRUPT

**Watch logs** for:
```
DEBUG - transcript is filler-only while agent speaking -> ignore
INFO - found command word -> interrupt
INFO - accepted interruption while agent speaking
```

**Full guide**: See `REAL_WORLD_TESTING_GUIDE.md` for detailed instructions.

---

## 📋 Implementation Details

### New Modules Added

#### 1. `interrupt_handler.py` (`livekit-agents/livekit/agents/interrupt_handler.py`)
- **Purpose**: Core filler-aware interrupt decision logic
- **Key Class**: `InterruptHandler`
- **Main Method**: `should_interrupt(transcript: str, confidence: float | None, agent_speaking: bool) -> bool`
- **Features**:
  - Multi-language filler detection (English + Hindi by default)
  - Cross-language tokenization with Unicode normalization
  - Command word detection (always interrupts)
  - Low-confidence filtering
  - Dynamic language management API
  - Backward compatible with legacy single-language mode

#### 2. `multi_lang_filler_loader.py` (`livekit-agents/livekit/agents/multi_lang_filler_loader.py`)
- **Purpose**: Multi-language filler word configuration and management
- **Key Class**: `MultiLangFillerLoader`
- **Features**:
  - JSON-based language → fillers mapping
  - Unicode normalization (NFKC) for Devanagari + Latin scripts
  - Runtime language addition/removal
  - Environment variable configuration
  - Default English + Hindi support

### Integration Point

**Modified**: `agent_activity.py` (`livekit-agents/livekit/agents/voice/agent_activity.py`)
- **Line ~77**: Import `InterruptHandler`
- **Line ~141**: Instantiate `self._interrupt_handler = InterruptHandler()`
- **Lines ~1363-1376**: Consult handler before committing user turn:
  ```python
  should = self._interrupt_handler.should_interrupt(
      info.new_transcript, 
      info.transcript_confidence, 
      agent_speaking
  )
  if not should:
      # Skip committing (it was filler)
  ```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `MULTI_LANG_IGNORED_WORDS_JSON` | JSON string | See below | Multi-language filler configuration |
| `INTERRUPT_IGNORED_WORDS` | CSV string | `"uh,umm,hmm,haan"` | Legacy single-language mode |
| `INTERRUPT_CONFIDENCE_THRESHOLD` | Float (0-1) | `0.65` | Minimum confidence threshold |

### Default Configuration

```json
{
  "english": ["uh", "umm", "hmm", "er", "ah", "uhh", "um", "mm", "hm"],
  "hindi": ["haan", "hmm", "arey", "accha", "uhh", "mmm", "haan ji", "achha", "theek"]
}
```

### Configuration Methods

#### Method 1: Environment Variables (Recommended)

**Multi-Language Configuration**:
```powershell
# PowerShell
$env:MULTI_LANG_IGNORED_WORDS_JSON = '{"english": ["uh", "umm", "hmm"], "hindi": ["haan", "accha"], "spanish": ["pues", "este"]}'

# Bash (Linux/macOS)
export MULTI_LANG_IGNORED_WORDS_JSON='{"english": ["uh", "umm", "hmm"], "hindi": ["haan", "accha"]}'
```

**Confidence Threshold**:
```powershell
# PowerShell
$env:INTERRUPT_CONFIDENCE_THRESHOLD = "0.70"

# Bash
export INTERRUPT_CONFIDENCE_THRESHOLD="0.70"
```

**Legacy Single-Language Mode**:
```powershell
$env:INTERRUPT_IGNORED_WORDS = "uh,umm,hmm,haan,er"
```

#### Method 2: `.env` File

Create `.env` in your project root:
```bash
MULTI_LANG_IGNORED_WORDS_JSON={"english": ["uh", "umm"], "hindi": ["haan", "accha"]}
INTERRUPT_CONFIDENCE_THRESHOLD=0.65
```

Load with `python-dotenv`:
```python
from dotenv import load_dotenv
load_dotenv()

from livekit.agents.interrupt_handler import InterruptHandler
handler = InterruptHandler(use_multi_lang=True)
```

#### Method 3: Programmatic Configuration

```python
import json
from livekit.agents.interrupt_handler import InterruptHandler
from livekit.agents.multi_lang_filler_loader import MultiLangFillerLoader

# Custom configuration
config = json.dumps({
    "english": ["uh", "umm", "like"],
    "hindi": ["haan", "accha", "theek"],
    "spanish": ["pues", "este", "bueno"]
})

loader = MultiLangFillerLoader(config)
handler = InterruptHandler(
    use_multi_lang=True, 
    multi_lang_loader=loader,
    confidence_threshold=0.70
)
```

---

## ✅ Verified Features

### All Tests Passing ✓

#### 1. Single-Language Fillers
- ✅ English filler "uh" ignored while agent speaking
- ✅ Hindi filler "haan" ignored while agent speaking
- ✅ Fillers accepted as speech when agent is silent

#### 2. Mixed-Language Support
- ✅ Mixed filler "umm haan" (English + Hindi) ignored while agent speaking
- ✅ Cross-language normalization (case-insensitive, whitespace-trimmed)
- ✅ Spanish, French, German extensibility verified

#### 3. Command Word Detection
- ✅ Command "stop" always interrupts (even with fillers)
- ✅ Hindi command "rukko" always interrupts
- ✅ Mixed scenarios "haan wait" interrupt correctly

#### 4. Confidence Threshold
- ✅ Low confidence (0.3) ignored while agent speaking
- ✅ High confidence (0.9) processed normally
- ✅ Configurable threshold via env var

#### 5. Dynamic Language Management
- ✅ Add new language at runtime (`add_language_fillers()`)
- ✅ Remove language at runtime (`remove_language()`)
- ✅ Query supported languages (`get_supported_languages()`)

#### 6. Unicode & Normalization
- ✅ Devanagari script normalization (NFKC)
- ✅ Case-insensitive matching ("HAAN" == "haan")
- ✅ Whitespace handling ("  haan  " normalized)

#### 7. Backward Compatibility
- ✅ Legacy single-language mode works (`use_multi_lang=False`)
- ✅ Old `INTERRUPT_IGNORED_WORDS` env var still supported
- ✅ Existing code continues to work unchanged

### Test Results Summary

**Unit Tests**: 5/5 passed
```
✓ Hindi filler 'haan' → IGNORED (agent speaking)
✓ Mixed 'umm haan' → IGNORED (agent speaking)
✓ 'haan wait' → INTERRUPT (contains command)
✓ 'umm rukko' → INTERRUPT (Hindi command)
✓ 'haan' → ACCEPT (agent silent)
```

**Integration Tests**: 13/13 passed

**Total**: 18/18 tests passing ✓

---

## ⚠️ Known Issues & Limitations

### 1. Multi-Word Fillers Limited Support
- **Issue**: Tokenization splits on whitespace, so multi-word fillers like "haan ji" are treated as two separate tokens
- **Impact**: "haan ji" will be ignored only if both "haan" and "ji" are individually in the filler list
- **Workaround**: Add both words separately to filler list
- **Status**: By design (tokenizer limitation)

### 2. Very Noisy Transcripts
- **Issue**: Extremely noisy STT output with mixed garbage + fillers may not be handled optimally
- **Impact**: Low confidence threshold helps, but very rare edge cases may slip through
- **Workaround**: Ensure STT is properly tuned; increase confidence threshold
- **Status**: Minor, not observed in practice

### 3. Windows Console Unicode Output
- **Issue**: Unicode arrow characters (→, ✓) may cause encoding errors in Windows PowerShell
- **Impact**: Demo/test output may show encoding errors on some Windows systems
- **Workaround**: Demo and tests now use ASCII-safe characters
- **Status**: Fixed (tests use "PASS"/"FAIL" instead of ✓/✗)

### 4. Pytest Fixture Conflicts
- **Issue**: Repo's `conftest.py` has async fixtures that interfere with simple sync tests
- **Impact**: Some pytest tests may need `@pytest.mark.skip_autouse_fixtures`
- **Workaround**: Use standalone test script `tests/test_interrupt_standalone.py`
- **Status**: Documented; standalone tests provided

### Edge Cases Handled

✅ Empty transcript → ignored
✅ Null/None confidence → treated as high confidence
✅ Mixed case input → normalized
✅ Extra whitespace → trimmed
✅ Agent state unknown → defaults to safe behavior

---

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

# Verify
python -c "from livekit.agents.interrupt_handler import InterruptHandler; print('OK')"
```

### Tests fail with import errors

**Solution**:
```powershell
# Install test dependencies
python -m pip install pytest pytest-asyncio jiwer tiktoken scipy
```

### Virtual environment issues

**Solution**:
```powershell
# Recreate virtual environment
deactivate  # if active
Remove-Item -Recurse -Force .venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
python -m pip install -e livekit-agents
```

### Want to test with real voice?

See `REAL_WORLD_TESTING_GUIDE.md` for LiveKit server setup.

---

## 📦 Dependencies

### Python Version
- **Tested**: Python 3.12.3
- **Minimum**: Python 3.10+ (type hints compatibility)
- **Recommended**: Python 3.11 or 3.12

### Core Dependencies (from `pyproject.toml`)
```toml
aiohttp~=3.10
livekit<2,>=1.0.19
livekit-api<2,>=1.0.7
openai>=1.99.2
pydantic<3,>=2.0
```

### Test Dependencies (Optional)
```bash
pytest
pytest-asyncio
jiwer
tiktoken
scipy
```

### Live Testing Dependencies (Optional)
```bash
livekit-plugins-deepgram  # STT
livekit-plugins-openai    # LLM/TTS
livekit-plugins-silero    # VAD
```

---

## 📁 Directory Structure

```
livekit-agents/
├── livekit-agents/
│   └── livekit/
│       └── agents/
│           ├── interrupt_handler.py          # Core logic
│           ├── multi_lang_filler_loader.py   # Multi-language config
│           ├── tokenize/
│           │   └── basic.py                  # Tokenizer
│           └── voice/
│               └── agent_activity.py         # Integration point
├── tests/
│   ├── test_interrupt_standalone.py         # Unit tests (5 tests)
│   ├── test_multi_lang_interrupt.py         # Integration tests (13 tests)
│   ├── test_filler_console.py               # Interactive console
│   └── test_agent_live.py                   # Live voice testing
├── setup_and_test.ps1                       # One-command setup script
├── FILLER_DETECTION_GUIDE.md                # This file
├── REAL_WORLD_TESTING_GUIDE.md              # Live testing guide
└── MULTI_LANG_IMPLEMENTATION_SUMMARY.md     # Technical details
```

---

## 🎯 Success Checklist

Your filler avoidance system is working correctly if:

- [ ] **Install dependencies**: `python -m pip install -e livekit-agents`
- [ ] **Run unit tests**: `python tests/test_interrupt_standalone.py` → 5/5 pass
- [ ] **Interactive test**: `python tests/test_filler_console.py` → responds to inputs
- [ ] **Full test suite**: `python tests/test_multi_lang_interrupt.py` → 13/13 pass
- [ ] **Python REPL test**: Import handler, call `should_interrupt()`, verify behavior
- [ ] **Configuration**: Fillers ignored, commands interrupt, real speech interrupts
- [ ] **Edge cases**: Low confidence ignored, agent silent accepts fillers
- [ ] **Multi-language**: Add/remove languages dynamically

### Success Indicators

You're ready when:
- ✅ `python tests/test_interrupt_standalone.py` shows 5/5 passed
- ✅ `python -c "from livekit.agents.interrupt_handler import InterruptHandler; print('OK')"` works
- ✅ Interactive console test responds to your inputs
- ✅ Fillers are ignored when agent speaking
- ✅ Commands always interrupt
- ✅ Real speech interrupts correctly

---

## 📚 Additional Resources

- **Live Testing Guide**: `REAL_WORLD_TESTING_GUIDE.md` (LiveKit server setup, real voice testing)
- **Implementation Details**: `MULTI_LANG_IMPLEMENTATION_SUMMARY.md` (detailed architecture)
- **Main README**: `README.md` (search for "Filler-aware interruption handler")
- **Source Code**:
  - `livekit-agents/livekit/agents/interrupt_handler.py`
  - `livekit-agents/livekit/agents/multi_lang_filler_loader.py`
  - `livekit-agents/livekit/agents/voice/agent_activity.py` (integration)

---

## 🚀 Next Steps

1. **Get started**: Run `.\setup_and_test.ps1` (one command!)
2. **Test interactively**: `python tests/test_filler_console.py`
3. **Configure for your needs**: Set environment variables for your languages
4. **Integrate into your agent**: Use `InterruptHandler` in your LiveKit agent
5. **Test with real voice**: Follow `REAL_WORLD_TESTING_GUIDE.md`

---

## 💡 Platform-Specific Notes

### Windows PowerShell
- Use `.venv\Scripts\Activate.ps1` to activate venv
- JSON in env vars: Use single quotes around JSON, escape nested quotes if needed
- Unicode: Some Unicode characters may not display correctly; tests use ASCII-safe output

### Linux/macOS
- Use `source .venv/bin/activate` to activate venv
- JSON in env vars: Use single quotes, bash handles it fine
- Unicode: Full support, no issues

---

**Need Help?** Check the troubleshooting section above or review test cases in `tests/test_multi_lang_interrupt.py`.

**Ready to go?** 🚀 Start with `.\setup_and_test.ps1` or jump to [Quick Start](#-quick-start).
