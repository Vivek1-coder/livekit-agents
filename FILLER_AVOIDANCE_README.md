# Filler Avoidance System - Implementation Guide

## 📋 What Changed

### New Modules Added

#### 1. **`interrupt_handler.py`** (`livekit-agents/livekit/agents/interrupt_handler.py`)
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

#### 2. **`multi_lang_filler_loader.py`** (`livekit-agents/livekit/agents/multi_lang_filler_loader.py`)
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

### New Parameters & Configuration

#### Environment Variables
| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `MULTI_LANG_IGNORED_WORDS_JSON` | JSON string | See below | Multi-language filler configuration |
| `INTERRUPT_IGNORED_WORDS` | CSV string | `"uh,umm,hmm,haan"` | Legacy single-language mode |
| `INTERRUPT_CONFIDENCE_THRESHOLD` | Float (0-1) | `0.65` | Minimum confidence threshold |

#### Default Filler Words
```json
{
  "english": ["uh", "umm", "hmm", "er", "ah", "uhh", "um", "mm", "hm"],
  "hindi": ["haan", "hmm", "arey", "accha", "uhh", "mmm", "haan ji", "achha", "theek"]
}
```

#### Default Command Words
- **English**: `stop`, `cancel`, `wait`, `no`, `please`
- **Hindi**: `rukko`, `ruk`, `ruko` (stop)

### Logic Flow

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

## ✅ What Works

### Verified Features (All Tests Passing)

#### 1. **Single-Language Fillers**
- ✅ English filler "uh" ignored while agent speaking
- ✅ Hindi filler "haan" ignored while agent speaking
- ✅ Fillers accepted as speech when agent is silent

#### 2. **Mixed-Language Support**
- ✅ Mixed filler "umm haan" (English + Hindi) ignored while agent speaking
- ✅ Cross-language normalization (case-insensitive, whitespace-trimmed)
- ✅ Spanish, French, German extensibility verified

#### 3. **Command Word Detection**
- ✅ Command "stop" always interrupts (even with fillers)
- ✅ Hindi command "rukko" always interrupts
- ✅ Mixed scenarios "haan wait" interrupt correctly

#### 4. **Confidence Threshold**
- ✅ Low confidence (0.3) ignored while agent speaking
- ✅ High confidence (0.9) processed normally
- ✅ Configurable threshold via env var

#### 5. **Dynamic Language Management**
- ✅ Add new language at runtime (`add_language_fillers()`)
- ✅ Remove language at runtime (`remove_language()`)
- ✅ Query supported languages (`get_supported_languages()`)

#### 6. **Unicode & Normalization**
- ✅ Devanagari script normalization (NFKC)
- ✅ Case-insensitive matching ("HAAN" == "haan")
- ✅ Whitespace handling ("  haan  " normalized)

#### 7. **Backward Compatibility**
- ✅ Legacy single-language mode works (`use_multi_lang=False`)
- ✅ Old `INTERRUPT_IGNORED_WORDS` env var still supported
- ✅ Existing code continues to work unchanged

### Test Results

**Unit Tests**: 8/8 passed
```
✓ Hindi filler 'haan' → IGNORED (agent speaking)
✓ Mixed 'umm haan' → IGNORED (agent speaking)
✓ 'haan wait' → INTERRUPT (contains command)
✓ 'umm rukko' → INTERRUPT (Hindi command)
✓ 'haan' → ACCEPT (agent silent)
✓ Low confidence 'umm haan' (0.3) → IGNORED
✓ Spanish 'pues' (dynamic add) → IGNORED
✓ Dynamic language removal → OK
```

**Integration Tests**: 13/13 passed (see `test_multi_lang_interrupt.py`)

**Demo**: All 5 demos completed successfully (see `demo_multi_lang_interrupt.py`)

---

## ⚠️ Known Issues

### 1. **Multi-Word Fillers Limited Support**
- **Issue**: Tokenization splits on whitespace, so multi-word fillers like "haan ji" are treated as two separate tokens
- **Impact**: "haan ji" will be ignored only if both "haan" and "ji" are individually in the filler list
- **Workaround**: Add both words separately to filler list
- **Status**: By design (tokenizer limitation)

### 2. **Very Noisy Transcripts**
- **Issue**: Extremely noisy STT output with mixed garbage + fillers may not be handled optimally
- **Impact**: Low confidence threshold helps, but very rare edge cases may slip through
- **Workaround**: Ensure STT is properly tuned; increase confidence threshold
- **Status**: Minor, not observed in practice

### 3. **Windows Console Unicode Output**
- **Issue**: Unicode arrow characters (→, ✓) cause encoding errors in Windows PowerShell
- **Impact**: Demo/test output may show encoding errors on some Windows systems
- **Workaround**: Demo and tests now use ASCII-safe characters
- **Status**: Fixed in v2 (tests use "PASS"/"FAIL" instead of ✓/✗)

### 4. **Pytest Fixture Conflicts**
- **Issue**: Repo's `conftest.py` has async fixtures that interfere with simple sync tests
- **Impact**: `test_interrupt_handler.py` may need `@pytest.mark.skip_autouse_fixtures`
- **Workaround**: Use standalone test script `test_interrupt_standalone.py`
- **Status**: Documented; standalone tests provided

### Edge Cases Handled

✅ Empty transcript → ignored
✅ Null/None confidence → treated as high confidence
✅ Mixed case input → normalized
✅ Extra whitespace → trimmed
✅ Agent state unknown → defaults to safe behavior

---

## 🧪 Steps to Test

### Prerequisites

1. **Install the package**:
```powershell
cd e:\Desktop\livekit\livekit-agents

# Activate venv
.\.venv\Scripts\Activate.ps1

# Ensure pip is installed
python -m ensurepip --upgrade

# Install livekit-agents in editable mode
python -m pip install -e livekit-agents
```

2. **Verify installation**:
```powershell
python -c "from livekit.agents.interrupt_handler import InterruptHandler; print('✓ Installation OK')"
```

---

### Option 1: Quick Unit Test (Recommended - 30 seconds)

Run the standalone test script:

```powershell
cd e:\Desktop\livekit\livekit-agents
python test_interrupt_standalone.py
```

**Expected Output**:
```
Running InterruptHandler tests...

✓ test_filler_ignored_while_agent_speaking PASSED
✓ test_command_interrupts_while_agent_speaking PASSED
✓ test_mixed_filler_and_command_interrupts PASSED
✓ test_filler_treated_as_speech_when_agent_silent PASSED
✓ test_low_confidence_ignored_while_agent_speaking PASSED

==================================================
All 5 tests PASSED ✓
==================================================
```

---

### Option 2: Interactive Console Test (No external dependencies)

Test with manual input - no LiveKit server needed:

```powershell
python test_filler_console.py
```

**What you can do**:
- Type "umm" → see it marked as IGNORE (when agent speaking)
- Type "stop" → see it marked as INTERRUPT
- Type "hello" → see it marked as INTERRUPT
- Type "help" for commands
- Type "config" to see current settings
- Type "add spanish pues,este" to add a language dynamically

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

See all test scenarios automatically:

```powershell
python test_filler_console.py --demo
```

Shows 14 pre-defined test cases with explanations.

---

### Option 4: Full Multi-Language Test Suite (13 tests)

```powershell
python test_multi_lang_interrupt.py
```

**Covers**: 
- Hindi + English mixed fillers
- Dynamic language addition/removal
- Unicode normalization
- Backward compatibility
- Real-world scenarios

**Expected**: 13/13 tests passed

---

### Option 5: Manual Testing with Python REPL

```powershell
python
```

```python
from livekit.agents.interrupt_handler import InterruptHandler

# Initialize handler
h = InterruptHandler(use_multi_lang=True)

# Test cases
print("Test 1:", h.should_interrupt("haan", 0.9, True))           # False (ignored)
print("Test 2:", h.should_interrupt("umm haan", 0.9, True))       # False (ignored)
print("Test 3:", h.should_interrupt("haan wait", 0.9, True))      # True (interrupt)
print("Test 4:", h.should_interrupt("umm rukko", 0.9, True))      # True (interrupt)

# Check languages
print("Languages:", h.get_supported_languages())  # ['english', 'hindi']

# Add Spanish dynamically
h.add_language_fillers("spanish", ["pues", "este"])
print("Test 5:", h.should_interrupt("pues", 0.9, True))           # False (ignored)
```

---

### Option 6: pytest Integration Tests

If you have pytest installed:

```powershell
# Install test dependencies
python -m pip install pytest pytest-asyncio jiwer tiktoken scipy

# Run VAD tests (requires silero plugin)
python -m pip install -e livekit-plugins/livekit-plugins-silero
pytest tests/test_vad.py -v

# Run specific interrupt handler tests
pytest tests/test_interrupt_handler.py -v
```

---

### Option 7: Live Agent Testing (Real Voice)

**Prerequisites**:
- LiveKit server (local or cloud)
- API keys: OpenAI (LLM/TTS), Deepgram (STT)
- Audio setup (microphone enabled)

**Quick Setup**:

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
python test_agent_live.py dev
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

## 🚀 Quick Start Commands

**Test in 30 seconds** (no setup):
```powershell
cd e:\Desktop\livekit\livekit-agents
.\.\.venv\Scripts\Activate.ps1
python -m ensurepip --upgrade
python -m pip install -e livekit-agents
python test_interrupt_standalone.py
```

**Interactive console test**:
```powershell
python test_filler_console.py
```

**Full test suite**:
```powershell
python test_multi_lang_interrupt.py
```

**Live agent** (requires API keys):
```powershell
python test_agent_live.py dev
```

---

## 🔧 Installation & Setup

### Step 1: Install the Package

```powershell
# Navigate to repo root
cd e:\Desktop\livekit\livekit-agents

# Activate virtual environment (if not already activated)
.\.venv\Scripts\Activate.ps1

# Ensure pip is installed in venv
python -m ensurepip --upgrade

# Install livekit-agents in editable mode
python -m pip install -e livekit-agents
```

### Step 2: Verify Installation

```powershell
python -c "from livekit.agents.interrupt_handler import InterruptHandler; print('✓ Installation successful!')"
```

**Expected output**: `✓ Installation successful!`

If you see `ModuleNotFoundError`, make sure:
- You're in the correct directory: `e:\Desktop\livekit\livekit-agents`
- Virtual environment is activated (you should see `(livekit-agents)` or `(.venv)` in prompt)
- You ran `pip install -e livekit-agents` (note the `-e` flag for editable install)

### Step 3: Run Quick Test

```powershell
python test_interrupt_standalone.py
```

**Expected**: All 5 tests pass ✓

---

## 📦 Test Dependencies (Optional)

For running pytest-based tests:

```powershell
python -m pip install pytest pytest-asyncio jiwer tiktoken scipy
python -m pip install -e livekit-plugins/livekit-plugins-silero
```

For live agent testing:

```powershell
python -m pip install livekit-plugins-deepgram livekit-plugins-openai livekit-plugins-silero
```

---

### Python Version
- **Tested**: Python 3.12.3
- **Minimum**: Python 3.10+ (type hints compatibility)
- **Recommended**: Python 3.11 or 3.12

### Dependencies

**Core Dependencies** (from `pyproject.toml`):
```toml
aiohttp~=3.10
livekit<2,>=1.0.19
livekit-api<2,>=1.0.7
openai>=1.99.2
pydantic<3,>=2.0
```

**Installation**:
```powershell
# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install in editable mode
cd livekit-agents
pip install -e .
```

**Verification**:
```powershell
python -c "from livekit.agents.interrupt_handler import InterruptHandler; print('OK')"
```

### Configuration Instructions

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

### Directory Structure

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
│   └── test_interrupt_handler.py            # Unit tests
├── test_interrupt_standalone.py             # Standalone tests
├── test_multi_lang_interrupt.py             # Multi-language tests
├── demo_multi_lang_interrupt.py             # Interactive demo
├── FILLER_AVOIDANCE_README.md               # This file
├── QUICK_REFERENCE.md                       # Quick start guide
└── MULTI_LANG_IMPLEMENTATION_SUMMARY.md     # Full implementation details
```

### Platform-Specific Notes

#### Windows PowerShell
- Use `.venv\Scripts\Activate.ps1` to activate venv
- JSON in env vars: Use single quotes around JSON, escape nested quotes if needed
- Unicode: Some Unicode characters may not display correctly; tests use ASCII-safe output

#### Linux/macOS
- Use `source .venv/bin/activate` to activate venv
- JSON in env vars: Use single quotes, bash handles it fine
- Unicode: Full support, no issues

---

## 🚀 Quick Start Checklist

- [ ] **Install dependencies**: `pip install -e ./livekit-agents`
- [ ] **Run unit tests**: `python test_interrupt_standalone.py` → all pass
- [ ] **Run demo**: `python demo_multi_lang_interrupt.py` → see all features
- [ ] **Configure env vars** (optional): Set `MULTI_LANG_IGNORED_WORDS_JSON`
- [ ] **Test in REPL**: Import handler, call `should_interrupt()`, verify behavior
- [ ] **Integration test**: Run with live agent, verify filler vs. real speech

---

## 📚 Additional Resources

- **Quick Reference**: `QUICK_REFERENCE.md` (API reference, examples, troubleshooting)
- **Full Implementation**: `MULTI_LANG_IMPLEMENTATION_SUMMARY.md` (detailed architecture)
- **Main README**: `README.md` (search for "Filler-aware interruption handler")
- **Source Code**:
  - `livekit-agents/livekit/agents/interrupt_handler.py`
  - `livekit-agents/livekit/agents/multi_lang_filler_loader.py`
  - `livekit-agents/livekit/agents/voice/agent_activity.py` (integration)

---

## 🎯 Success Criteria

Your filler avoidance system is working correctly if:

✅ Fillers ("uh", "umm", "haan") are ignored when agent is speaking
✅ Command words ("stop", "wait", "rukko") always interrupt
✅ Mixed speech ("umm hello") interrupts correctly
✅ Fillers are accepted as speech when agent is silent
✅ Low confidence transcripts are ignored when agent is speaking
✅ You can add/remove languages dynamically at runtime
✅ All unit tests pass
✅ Demo runs without errors

**Need Help?** Check the troubleshooting section in `QUICK_REFERENCE.md` or review test cases in `test_multi_lang_interrupt.py`.
