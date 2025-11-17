"""
Multi-language filler word configuration and management.

This module provides utilities for loading, managing, and dynamically updating
filler words across multiple languages for the interruption handler.
"""

import json
import logging
import os
import unicodedata
from typing import Dict, List, Set

logger = logging.getLogger(__name__)


class MultiLangFillerLoader:
    """Manages filler words across multiple languages with dynamic updates."""
    
    # Default filler words for supported languages
    DEFAULT_FILLERS = {
        "english": ["uh", "umm", "hmm", "er", "ah", "uhh", "um", "mm", "hm"],
        "hindi": ["haan", "hmm", "arey", "accha", "uhh", "mmm", "haan ji", "achha", "theek"]
    }
    
    def __init__(self, config_json: str = None):
        """
        Initialize the multi-language filler loader.
        
        Args:
            config_json: JSON string mapping language -> list of filler words.
                        Format: '{"english": ["uh", "umm"], "hindi": ["haan", "accha"]}'
                        If None, uses DEFAULT_FILLERS.
        """
        self._fillers: Dict[str, Set[str]] = {}
        self._load_fillers(config_json)
    
    def _load_fillers(self, config_json: str = None) -> None:
        """Load filler words from JSON config or defaults."""
        if config_json:
            try:
                raw_config = json.loads(config_json)
                if not isinstance(raw_config, dict):
                    raise ValueError("Config must be a dictionary mapping language -> fillers")
                
                # Normalize and validate
                for lang, fillers in raw_config.items():
                    if not isinstance(fillers, list):
                        raise ValueError(f"Fillers for language '{lang}' must be a list")
                    
                    normalized_fillers = {self._normalize_text(f) for f in fillers if f}
                    self._fillers[lang.lower()] = normalized_fillers
                
                logger.info(f"Loaded custom filler config for languages: {list(self._fillers.keys())}")
            
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Failed to parse MULTI_LANG_IGNORED_WORDS_JSON: {e}. Using defaults.")
                self._load_defaults()
        else:
            self._load_defaults()
    
    def _load_defaults(self) -> None:
        """Load default filler words."""
        for lang, fillers in self.DEFAULT_FILLERS.items():
            self._fillers[lang] = {self._normalize_text(f) for f in fillers}
        
        logger.info(f"Loaded default filler words for languages: {list(self._fillers.keys())}")
    
    @staticmethod
    def _normalize_text(text: str) -> str:
        """
        Normalize text for consistent matching across languages.
        
        - Converts to lowercase
        - Strips whitespace
        - Normalizes Unicode (NFKC form for Hindi/English compatibility)
        
        Args:
            text: Input text to normalize
            
        Returns:
            Normalized text
        """
        if not text:
            return ""
        
        # Unicode normalization (handles Devanagari and Latin scripts)
        normalized = unicodedata.normalize('NFKC', text)
        
        # Lowercase and strip
        return normalized.lower().strip()
    
    def get_all_fillers(self) -> Set[str]:
        """
        Get all filler words across all languages as a single set.
        
        Returns:
            Set of all normalized filler words
        """
        all_fillers = set()
        for fillers in self._fillers.values():
            all_fillers.update(fillers)
        return all_fillers
    
    def get_fillers_by_language(self, language: str) -> Set[str]:
        """
        Get filler words for a specific language.
        
        Args:
            language: Language code (e.g., "english", "hindi")
            
        Returns:
            Set of filler words for that language, empty set if not found
        """
        return self._fillers.get(language.lower(), set())
    
    def is_filler(self, word: str) -> bool:
        """
        Check if a word is a filler in any supported language.
        
        Args:
            word: Word to check (will be normalized)
            
        Returns:
            True if word is a filler in any language
        """
        normalized_word = self._normalize_text(word)
        return normalized_word in self.get_all_fillers()
    
    def add_language(self, language: str, fillers: List[str]) -> None:
        """
        Dynamically add or update filler words for a language.
        
        Args:
            language: Language code
            fillers: List of filler words to add
        """
        normalized_fillers = {self._normalize_text(f) for f in fillers if f}
        self._fillers[language.lower()] = normalized_fillers
        logger.info(f"Added/updated language '{language}' with {len(normalized_fillers)} fillers")
    
    def remove_language(self, language: str) -> bool:
        """
        Remove a language from the filler configuration.
        
        Args:
            language: Language code to remove
            
        Returns:
            True if language was removed, False if it didn't exist
        """
        lang_key = language.lower()
        if lang_key in self._fillers:
            del self._fillers[lang_key]
            logger.info(f"Removed language '{language}'")
            return True
        return False
    
    def get_supported_languages(self) -> List[str]:
        """
        Get list of currently supported languages.
        
        Returns:
            List of language codes
        """
        return list(self._fillers.keys())
    
    def to_json(self) -> str:
        """
        Export current configuration as JSON string.
        
        Returns:
            JSON string representation of current filler configuration
        """
        # Convert sets to lists for JSON serialization
        config = {lang: list(fillers) for lang, fillers in self._fillers.items()}
        return json.dumps(config, ensure_ascii=False, indent=2)


def load_from_env() -> MultiLangFillerLoader:
    """
    Load filler configuration from environment variable.
    
    Reads MULTI_LANG_IGNORED_WORDS_JSON environment variable.
    Falls back to defaults if not set or invalid.
    
    Returns:
        Configured MultiLangFillerLoader instance
    """
    config_json = os.getenv("MULTI_LANG_IGNORED_WORDS_JSON")
    return MultiLangFillerLoader(config_json)
