from __future__ import annotations

import os
import logging
from typing import Iterable, Set, Optional

from .tokenize.basic import split_words
from .multi_lang_filler_loader import MultiLangFillerLoader, load_from_env

logger = logging.getLogger("livekit.agents.interrupt_handler")


class InterruptHandler:
    """Multi-language filler-aware interrupt decision helper.

    Supports detection of filler words across multiple languages (English, Hindi, and extensible).

    Usage: create an instance and call `should_interrupt(transcript, confidence, agent_speaking)`.

    Decision rules (configurable):
    - If agent is speaking and transcript consists only of filler words (across all languages) -> ignore
    - If agent is silent and transcript is filler -> treat as speech (interrupt)
    - If transcript contains both filler and meaningful words -> interrupt
    - If transcript confidence is below threshold while agent is speaking -> ignore
    - Certain command words (e.g. "stop") always interrupt
    - Supports Hindi + English mixed transcripts with proper Unicode normalization
    """

    DEFAULT_IGNORED = {"uh", "umm", "hmm", "haan"}  # Legacy fallback
    DEFAULT_COMMANDS = {"stop", "cancel", "wait", "no", "please", "rukko", "ruk", "ruko"}

    def __init__(
        self,
        ignored_words: Iterable[str] | None = None,
        confidence_threshold: float | None = None,
        use_multi_lang: bool = True,
        multi_lang_loader: Optional[MultiLangFillerLoader] = None,
    ) -> None:
        """
        Initialize InterruptHandler with multi-language support.
        
        Args:
            ignored_words: Legacy single-language ignored words (overrides multi-lang if provided)
            confidence_threshold: Minimum confidence to accept interruptions while agent speaking
            use_multi_lang: Enable multi-language filler detection (default: True)
            multi_lang_loader: Custom MultiLangFillerLoader instance (uses env config if None)
        """
        self.use_multi_lang = use_multi_lang
        
        # Initialize multi-language loader
        if use_multi_lang:
            if multi_lang_loader is not None:
                self.multi_lang_loader = multi_lang_loader
            else:
                # Try to load from environment, fallback to defaults
                try:
                    self.multi_lang_loader = load_from_env()
                    logger.info(
                        f"Multi-language support enabled. Languages: {self.multi_lang_loader.get_supported_languages()}"
                    )
                except Exception as e:
                    logger.warning(f"Failed to load multi-lang config: {e}. Falling back to single-language mode.")
                    self.use_multi_lang = False
                    self.multi_lang_loader = None
        else:
            self.multi_lang_loader = None
        
        # Legacy single-language support (backward compatible)
        env_ignored = os.getenv("INTERRUPT_IGNORED_WORDS")
        if ignored_words is None and env_ignored:
            ignored_words = [w.strip() for w in env_ignored.split(",") if w.strip()]

        self.ignored_words: Set[str] = set(w.lower() for w in (ignored_words or self.DEFAULT_IGNORED))

        # Confidence threshold configuration
        env_conf = os.getenv("INTERRUPT_CONFIDENCE_THRESHOLD")
        if confidence_threshold is None and env_conf:
            try:
                confidence_threshold = float(env_conf)
            except Exception:
                confidence_threshold = 0.65

        self.confidence_threshold = confidence_threshold if confidence_threshold is not None else 0.65

        # Command words that always trigger interrupts (support Hindi commands)
        self.command_words: Set[str] = set(w.lower() for w in self.DEFAULT_COMMANDS)

    def update_ignored_words(self, words: Iterable[str]) -> None:
        """Update legacy ignored words (single-language mode)."""
        self.ignored_words = set(w.lower() for w in words)

    def update_confidence_threshold(self, thresh: float) -> None:
        """Update confidence threshold."""
        self.confidence_threshold = float(thresh)
    
    def add_language_fillers(self, language: str, fillers: list[str]) -> None:
        """
        Dynamically add or update filler words for a language at runtime.
        
        Args:
            language: Language code (e.g., "hindi", "spanish")
            fillers: List of filler words for that language
        """
        if not self.use_multi_lang or self.multi_lang_loader is None:
            logger.warning("Multi-language mode is disabled. Cannot add language fillers.")
            return
        
        self.multi_lang_loader.add_language(language, fillers)
        logger.info(f"Dynamically added/updated language '{language}' with {len(fillers)} fillers")
    
    def remove_language(self, language: str) -> bool:
        """
        Remove a language from filler detection at runtime.
        
        Args:
            language: Language code to remove
            
        Returns:
            True if removed, False if not found
        """
        if not self.use_multi_lang or self.multi_lang_loader is None:
            logger.warning("Multi-language mode is disabled. Cannot remove language.")
            return False
        
        return self.multi_lang_loader.remove_language(language)
    
    def get_supported_languages(self) -> list[str]:
        """
        Get list of currently supported languages.
        
        Returns:
            List of language codes, empty if multi-lang disabled
        """
        if not self.use_multi_lang or self.multi_lang_loader is None:
            return []
        return self.multi_lang_loader.get_supported_languages()

    def _tokenize(self, text):
        """
        Tokenize text with support for mixed Hindi + English transcripts.
        Handles Unicode normalization for Devanagari script.
        """
        try:
            toks = split_words(text, split_character=True)
        except Exception:
            toks = [t.strip() for t in text.split() if t.strip()]

        normalized = []
        for t in toks:
            if not t:
                continue
            # If t is a tuple, take the first element that is a string
            if isinstance(t, tuple):
                t = next((x for x in t if isinstance(x, str)), None)
            if not isinstance(t, str):
                continue
            
            # Use multi-lang normalization if enabled
            if self.use_multi_lang and self.multi_lang_loader:
                normalized_word = self.multi_lang_loader._normalize_text(t)
            else:
                normalized_word = t.lower()
            
            normalized.append(normalized_word)
        
        return normalized
    
    def _is_filler_word(self, word: str) -> bool:
        """
        Check if a word is a filler in any supported language.
        
        Args:
            word: Normalized word to check
            
        Returns:
            True if word is a filler word
        """
        if self.use_multi_lang and self.multi_lang_loader:
            return self.multi_lang_loader.is_filler(word)
        else:
            # Legacy single-language mode
            return word in self.ignored_words

    def should_interrupt(self, transcript: str, confidence: float | None, agent_speaking: bool) -> bool:
        """Return True to treat the transcript as an interruption (i.e. handle it),
        False to ignore it as filler while agent is speaking.

        This is synchronous and designed to be cheap for real-time use.
        Supports multi-language filler detection (Hindi + English + extensible).
        """
        text = (transcript or "").strip()
        toks = self._tokenize(text)

        if not toks:
            logger.debug("interrupt_handler: empty transcript -> ignore")
            return False

        # low confidence: if agent speaking, ignore
        if agent_speaking and confidence is not None and confidence < self.confidence_threshold:
            logger.info(
                "interrupt_handler: ignoring low-confidence transcript while agent speaking",
                extra={"transcript": transcript, "confidence": confidence},
            )
            return False

        # if any command word present, always interrupt (supports Hindi commands like "rukko")
        if any(w in self.command_words for w in toks):
            logger.info(
                "interrupt_handler: found command word -> interrupt",
                extra={"transcript": transcript},
            )
            return True

        # classify tokens as filler vs content (multi-language aware)
        non_filler = [t for t in toks if not self._is_filler_word(t)]
        filler_only = len(non_filler) == 0

        if agent_speaking:
            if filler_only:
                detected_langs = []
                if self.use_multi_lang and self.multi_lang_loader:
                    for lang in self.multi_lang_loader.get_supported_languages():
                        lang_fillers = self.multi_lang_loader.get_fillers_by_language(lang)
                        if any(t in lang_fillers for t in toks):
                            detected_langs.append(lang)
                
                logger.debug(
                    "interrupt_handler: transcript is filler-only while agent speaking -> ignore",
                    extra={
                        "transcript": transcript,
                        "detected_languages": detected_langs if detected_langs else ["legacy"]
                    }
                )
                return False
            # mixed or contentful speech should interrupt
            logger.info(
                "interrupt_handler: accepted interruption while agent speaking (contains meaningful speech)",
                extra={"transcript": transcript, "non_filler_words": non_filler}
            )
            return True
        else:
            # agent silent: treat fillers as speech events (so we accept)
            logger.debug("interrupt_handler: agent silent -> accept transcript", extra={"transcript": transcript})
            return True
