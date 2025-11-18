# Real-World Testing Guide - Filler Detection

This guide shows you how to test the filler detection system with actual voice input.

## 🎯 Testing Options

### Option 1: Console Interactive Test (QUICKEST - No setup needed)

Test the logic directly without audio:

```powershell
cd e:\Desktop\livekit\livekit-agents
.venv\Scripts\python.exe test_filler_console.py
```

**What it does:**
- Type transcripts manually (e.g., "umm", "stop", "hello")
- See immediately whether they'd be ignored or interrupt
- Change agent state (speaking/silent) and confidence levels
- Add/remove languages dynamically

**Example session:**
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

### Option 2: Automated Demo Mode

Run pre-defined test cases:

```powershell
.venv\Scripts\python.exe test_filler_console.py --demo
```

Shows 14 test scenarios with explanations.

---

### Option 3: Full Voice Agent Test (Real Audio)

#### Prerequisites

1. **LiveKit Server** (choose one):
   - **Cloud**: Sign up at https://cloud.livekit.io (free tier available)
   - **Local**: Run `docker run -p 7880:7880 -p 7881:7881 livekit/livekit-server`

2. **API Keys** (get from providers):
   - OpenAI: https://platform.openai.com/api-keys (for LLM/TTS)
   - Deepgram: https://deepgram.com (for STT)

3. **LiveKit Credentials** (from LiveKit dashboard):
   - URL, API Key, API Secret

#### Setup Steps

1. **Set environment variables**:

```powershell
# LiveKit credentials
$env:LIVEKIT_URL = "wss://your-project.livekit.cloud"
$env:LIVEKIT_API_KEY = "APIxxxxxxxxx"
$env:LIVEKIT_API_SECRET = "secretxxxxxxxxx"

# Provider API keys
$env:OPENAI_API_KEY = "sk-xxxxxxxxxx"
$env:DEEPGRAM_API_KEY = "xxxxxxxxxx"

# Optional: Configure filler detection
$env:MULTI_LANG_IGNORED_WORDS_JSON = '{"english": ["uh", "umm", "hmm"], "hindi": ["haan", "accha"]}'
$env:INTERRUPT_CONFIDENCE_THRESHOLD = "0.65"
```

2. **Install required plugins**:

```powershell
pip install livekit-plugins-deepgram livekit-plugins-openai livekit-plugins-silero
```

3. **Run the test agent**:

```powershell
python test_agent_live.py dev
```

4. **Connect a client**:
   - Open https://agents-playground.livekit.io
   - Enter your LiveKit URL
   - Connect with microphone enabled
   - Start speaking!

#### What to Test

**Test Scenario 1: Fillers While Agent Speaking**
1. Wait for agent to start speaking
2. Say "umm" or "haan" while agent is talking
3. **Expected**: Filler is IGNORED, agent keeps talking
4. **Check logs**: Should see `"transcript is filler-only while agent speaking -> ignore"`

**Test Scenario 2: Commands While Agent Speaking**
1. Wait for agent to start speaking
2. Say "stop" or "wait" while agent is talking
3. **Expected**: Agent STOPS immediately
4. **Check logs**: Should see `"found command word -> interrupt"`

**Test Scenario 3: Real Speech While Agent Speaking**
1. Wait for agent to start speaking
2. Say "hello there" or "tell me more" while agent is talking
3. **Expected**: Agent STOPS, processes your speech
4. **Check logs**: Should see `"accepted interruption while agent speaking"`

**Test Scenario 4: Mixed Filler + Command**
1. Wait for agent to start speaking
2. Say "umm wait" or "haan stop" while agent is talking
3. **Expected**: Agent STOPS (command word detected)
4. **Check logs**: Should see `"found command word -> interrupt"`

**Test Scenario 5: Low Confidence**
1. Wait for agent to start speaking
2. Mumble something unclear
3. **Expected**: If confidence < 0.65, should be ignored
4. **Check logs**: Should see `"ignoring low-confidence transcript"`

---

## 📊 Reading the Logs

When testing, watch for these log messages:

### Filler Detected (Ignored)
```
DEBUG - interrupt_handler: transcript is filler-only while agent speaking -> ignore
INFO - ignored filler/interruption according to interrupt handler
```

### Real Speech (Interrupt)
```
INFO - interrupt_handler: accepted interruption while agent speaking
```

### Command Word (Always Interrupt)
```
INFO - interrupt_handler: found command word -> interrupt
```

### Low Confidence (Ignored)
```
INFO - interrupt_handler: ignoring low-confidence transcript while agent speaking
```

### Agent Silent (Always Accept)
```
DEBUG - interrupt_handler: agent silent -> accept transcript
```

---

## 🧪 Validation Checklist

Use this checklist to verify everything works:

- [ ] **English filler ignored**: Say "umm" while agent speaks → ignored ✅
- [ ] **Hindi filler ignored**: Say "haan" while agent speaks → ignored ✅
- [ ] **Mixed filler ignored**: Say "umm haan" while agent speaks → ignored ✅
- [ ] **Command interrupts**: Say "stop" while agent speaks → interrupts ✅
- [ ] **Hindi command interrupts**: Say "rukko" while agent speaks → interrupts ✅
- [ ] **Real speech interrupts**: Say "hello" while agent speaks → interrupts ✅
- [ ] **Filler accepted when silent**: Say "umm" when agent silent → accepted ✅
- [ ] **Low confidence ignored**: Mumble while agent speaks → ignored ✅
- [ ] **Mixed speech interrupts**: Say "umm hello" while agent speaks → interrupts ✅

---

## 🔧 Troubleshooting

### Issue: No logs appearing
**Solution**: Check logging levels in the script or run with:
```powershell
$env:LIVEKIT_LOG_LEVEL = "debug"
python test_agent_live.py dev
```

### Issue: All speech interrupts (fillers not ignored)
**Solution**: Verify handler is enabled. Check `agent_activity.py` has:
```python
self._interrupt_handler = InterruptHandler()
```

### Issue: Nothing interrupts
**Solution**: Check `allow_interruptions=True` in `AgentSession`

### Issue: Wrong language fillers
**Solution**: Set custom fillers:
```powershell
$env:MULTI_LANG_IGNORED_WORDS_JSON = '{"english": ["uh", "um"], "hindi": ["haan"]}'
```

### Issue: Commands not interrupting
**Solution**: Check command words list. Add custom commands:
```python
handler.command_words.add("pause")
handler.command_words.add("hold")
```

---

## 📈 Performance Validation

To verify real-time performance:

```powershell
# Run with timing logs
python test_filler_console.py
```

Then add this code to `interrupt_handler.py` temporarily:

```python
import time

def should_interrupt(self, transcript: str, confidence: float | None, agent_speaking: bool) -> bool:
    start = time.perf_counter()
    result = # ... existing logic
    elapsed = (time.perf_counter() - start) * 1000
    logger.debug(f"Decision time: {elapsed:.2f}ms")
    return result
```

**Expected**: Decision time < 5ms (typically 1-2ms)

---

## 🎬 Quick Start Commands

**Console test (no setup)**:
```powershell
python test_filler_console.py
```

**Auto demo**:
```powershell
python test_filler_console.py --demo
```

**Full agent (requires setup)**:
```powershell
# Set credentials first, then:
python test_agent_live.py dev
```

---

## 📝 Recording Test Results

Create a simple log to track your testing:

```
Test Date: [DATE]
Agent State: Speaking
Input: "umm"
Expected: Ignore
Actual: Ignore
Status: ✅ PASS

Test Date: [DATE]
Agent State: Speaking
Input: "stop"
Expected: Interrupt
Actual: Interrupt
Status: ✅ PASS
```

---

## 🎯 Success Criteria

Your filler detection is working correctly if:

✅ Fillers like "uh", "umm", "haan" are ignored when agent speaks
✅ Command words like "stop", "wait", "rukko" always interrupt
✅ Real speech like "hello", "tell me more" interrupts agent
✅ Fillers are accepted as speech when agent is silent
✅ Low confidence transcripts are ignored when agent speaks
✅ Decision time is under 5ms (no noticeable lag)
✅ Logs show clear reasoning for each decision

**You're ready for production!** 🚀
