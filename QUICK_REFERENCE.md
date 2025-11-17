# Multi-Language Interrupt Handler - Quick Reference

## 🚀 Quick Start

```python
from livekit.agents.interrupt_handler import InterruptHandler

# Enable multi-language mode (English + Hindi by default)
handler = InterruptHandler(use_multi_lang=True)

# Use it
should_interrupt = handler.should_interrupt(
    transcript="umm haan",
    confidence=0.9,
    agent_speaking=True
)
# Returns: False (both are fillers, ignored)
```

---

## 🌍 Supported Languages (Default)

| Language | Fillers |
|----------|---------|
| English | uh, umm, hmm, er, ah, uhh, um, mm, hm |
| Hindi | haan, hmm, arey, accha, uhh, mmm, haan ji, achha, theek |

---

## ⚙️ Configuration Methods

### 1. Environment Variable (JSON)
```powershell
$env:MULTI_LANG_IGNORED_WORDS_JSON = '{"english": ["uh", "umm"], "hindi": ["haan", "accha"]}'
```

### 2. Custom Loader
```python
import json
from livekit.agents.multi_lang_filler_loader import MultiLangFillerLoader

config = json.dumps({
    "english": ["uh", "umm"],
    "hindi": ["haan", "accha"],
    "spanish": ["pues", "este"]
})

loader = MultiLangFillerLoader(config)
handler = InterruptHandler(use_multi_lang=True, multi_lang_loader=loader)
```

### 3. Dynamic Updates
```python
# Add language at runtime
handler.add_language_fillers("french", ["euh", "ben", "alors"])

# Remove language
handler.remove_language("hindi")

# Check languages
handler.get_supported_languages()  # ['english', 'french']
```

---

## 📊 Behavior Matrix

| Input | Agent State | Result | Reason |
|-------|------------|--------|---------|
| `"haan"` | Speaking | IGNORE | Hindi filler only |
| `"umm haan"` | Speaking | IGNORE | Mixed filler (English + Hindi) |
| `"haan wait"` | Speaking | INTERRUPT | Contains command "wait" |
| `"umm rukko"` | Speaking | INTERRUPT | Contains Hindi command "rukko" |
| `"haan"` | Silent | ACCEPT | Treat as speech when agent silent |
| `"umm haan"` (conf=0.3) | Speaking | IGNORE | Low confidence |

---

## 🎯 Command Words

### English
`stop`, `cancel`, `wait`, `no`, `please`

### Hindi
`rukko`, `ruk`, `ruko` (stop)

---

## 🧪 Testing

### Quick Test
```python
from livekit.agents.interrupt_handler import InterruptHandler

h = InterruptHandler(use_multi_lang=True)

# Test cases
print(h.should_interrupt("haan", 0.9, True))           # False (Hindi filler)
print(h.should_interrupt("umm haan", 0.9, True))       # False (mixed filler)
print(h.should_interrupt("haan wait", 0.9, True))      # True (command)
print(h.get_supported_languages())                      # ['english', 'hindi']
```

### Run Demo
```powershell
python demo_multi_lang_interrupt.py
```

### Run Full Tests
```powershell
python test_multi_lang_interrupt.py
```

---

## 🔧 API Reference

### InterruptHandler

#### Constructor
```python
InterruptHandler(
    ignored_words=None,              # Legacy: single-language mode
    confidence_threshold=0.65,       # Min confidence (0-1)
    use_multi_lang=True,             # Enable multi-language
    multi_lang_loader=None           # Custom loader (optional)
)
```

#### Methods
```python
# Main decision method
should_interrupt(transcript: str, confidence: float, agent_speaking: bool) -> bool

# Language management
add_language_fillers(language: str, fillers: list[str]) -> None
remove_language(language: str) -> bool
get_supported_languages() -> list[str]

# Legacy methods
update_ignored_words(words: Iterable[str]) -> None
update_confidence_threshold(thresh: float) -> None
```

### MultiLangFillerLoader

#### Constructor
```python
MultiLangFillerLoader(config_json: str = None)
```

#### Methods
```python
get_all_fillers() -> Set[str]
get_fillers_by_language(language: str) -> Set[str]
is_filler(word: str) -> bool
add_language(language: str, fillers: List[str]) -> None
remove_language(language: str) -> bool
get_supported_languages() -> List[str]
to_json() -> str
```

---

## 💻 Integration Example

```python
from livekit.agents import VoiceAgent
from livekit.agents.interrupt_handler import InterruptHandler

class MyAgent(VoiceAgent):
    def __init__(self):
        super().__init__()
        
        # Initialize multi-language interrupt handler
        self.interrupt_handler = InterruptHandler(use_multi_lang=True)
        
        # Add custom language if needed
        self.interrupt_handler.add_language_fillers(
            "spanish", 
            ["pues", "este", "bueno"]
        )
    
    def on_transcript(self, transcript: str, confidence: float):
        # Check if should interrupt
        if self.interrupt_handler.should_interrupt(
            transcript=transcript,
            confidence=confidence,
            agent_speaking=self.is_speaking()
        ):
            # Process the interruption
            self.handle_interruption(transcript)
        else:
            # Ignore filler
            self.log_filler(transcript)
```

---

## 🌐 Adding New Languages

### Step 1: Define Fillers
```python
mandarin_fillers = ["嗯", "那个", "呃", "这个"]
german_fillers = ["äh", "ähm", "also", "ja"]
japanese_fillers = ["えー", "あの", "ええと"]
```

### Step 2: Add to Handler
```python
handler.add_language_fillers("mandarin", mandarin_fillers)
handler.add_language_fillers("german", german_fillers)
handler.add_language_fillers("japanese", japanese_fillers)
```

### Step 3: Test
```python
# Mandarin filler
handler.should_interrupt("嗯", 0.9, True)  # False

# German filler
handler.should_interrupt("äh ja", 0.9, True)  # False

# Japanese filler
handler.should_interrupt("えー", 0.9, True)  # False
```

---

## 🐛 Troubleshooting

### Issue: Languages not recognized
**Solution:** Check if multi-language mode is enabled:
```python
print(handler.use_multi_lang)  # Should be True
print(handler.get_supported_languages())  # Check loaded languages
```

### Issue: Unicode errors in console
**Solution:** Use ASCII-safe characters in print statements or configure console encoding:
```python
# Instead of: print(f"✓ Success")
print(f"Success")  # ASCII-safe
```

### Issue: Filler not being ignored
**Solution:** Check if word is in filler list:
```python
if handler.multi_lang_loader:
    print(handler.multi_lang_loader.is_filler("haan"))  # True/False
```

---

## 📚 Documentation

- **Full Implementation Details:** `MULTI_LANG_IMPLEMENTATION_SUMMARY.md`
- **Main README:** `README.md` (search for "Filler-aware interruption handler")
- **Source Code:** 
  - `livekit-agents/livekit/agents/interrupt_handler.py`
  - `livekit-agents/livekit/agents/multi_lang_filler_loader.py`

---

## ✅ Quick Checklist

- [ ] Install dependencies: `pip install -e ./livekit-agents`
- [ ] Import handler: `from livekit.agents.interrupt_handler import InterruptHandler`
- [ ] Initialize with multi-lang: `handler = InterruptHandler(use_multi_lang=True)`
- [ ] Test with Hindi: `handler.should_interrupt("haan", 0.9, True)`
- [ ] Test with mixed: `handler.should_interrupt("umm haan", 0.9, True)`
- [ ] Add custom language: `handler.add_language_fillers("spanish", ["pues"])`
- [ ] Verify: `handler.get_supported_languages()`

---

## 🎉 Ready to Go!

Your multi-language interrupt handler is configured and ready to use!

For questions or issues, refer to the full documentation or run the demo:
```powershell
python demo_multi_lang_interrupt.py
```
