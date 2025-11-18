"""
Live Agent Test - Real-time Filler Detection Demo

This script sets up a simple voice agent that you can talk to.
It will show logs when fillers are detected vs real speech.

Usage:
    python test_agent_live.py
"""

import asyncio
import logging
import os
from typing import Optional

from livekit import rtc
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    llm,
    stt,
    tts,
    vad,
)
from livekit.agents.voice import AgentSession
from livekit.plugins import deepgram, openai, silero

# Configure logging to see filler detection
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Enable debug logging for interrupt handler specifically
logging.getLogger("livekit.agents.interrupt_handler").setLevel(logging.DEBUG)
logging.getLogger("livekit.agents.voice.agent_activity").setLevel(logging.INFO)

logger = logging.getLogger(__name__)


async def entrypoint(ctx: JobContext):
    """Main entry point for the agent."""
    
    logger.info("=" * 80)
    logger.info("FILLER DETECTION TEST AGENT STARTED")
    logger.info("=" * 80)
    logger.info("")
    logger.info("This agent will log when it detects:")
    logger.info("  - Fillers (uh, umm, haan, etc.) -> IGNORED while agent speaks")
    logger.info("  - Real speech -> INTERRUPTS agent")
    logger.info("  - Commands (stop, wait, rukko) -> ALWAYS interrupts")
    logger.info("")
    logger.info("Try saying:")
    logger.info("  1. 'umm' or 'haan' while agent is speaking -> should be ignored")
    logger.info("  2. 'stop' or 'wait' while agent is speaking -> should interrupt")
    logger.info("  3. 'hello' or 'tell me more' -> should interrupt")
    logger.info("=" * 80)
    logger.info("")

    # Connect to the room
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    
    # Get participant (user)
    participant = await ctx.wait_for_participant()
    logger.info(f"Connected to participant: {participant.identity}")

    # Initialize STT (Speech-to-Text)
    # Try to use Deepgram if API key available, fallback to console input
    stt_provider = None
    if os.getenv("DEEPGRAM_API_KEY"):
        logger.info("Using Deepgram STT")
        stt_provider = deepgram.STT()
    else:
        logger.warning("No DEEPGRAM_API_KEY found. Using mock STT.")
        logger.warning("For real speech testing, set DEEPGRAM_API_KEY environment variable")
        # You could use OpenAI Whisper or other STT here
        pass

    # Initialize TTS (Text-to-Speech)
    tts_provider = None
    if os.getenv("OPENAI_API_KEY"):
        logger.info("Using OpenAI TTS")
        tts_provider = openai.TTS()
    else:
        logger.warning("No OPENAI_API_KEY found. Agent won't speak.")
        logger.warning("For full testing, set OPENAI_API_KEY environment variable")

    # Initialize VAD (Voice Activity Detection)
    vad_provider = silero.VAD.load()
    
    # Initialize LLM
    llm_provider = None
    if os.getenv("OPENAI_API_KEY"):
        llm_provider = openai.LLM()
    else:
        logger.warning("No OPENAI_API_KEY found. Using mock responses.")

    # Create chat context with initial prompt
    initial_ctx = llm.ChatContext()
    initial_ctx.messages.append(
        llm.ChatMessage(
            role="system",
            content=(
                "You are a helpful voice assistant. Keep your responses short (1-2 sentences). "
                "Talk slowly and clearly. Your purpose is to test filler word detection, "
                "so encourage the user to try interrupting you with words like 'umm', 'stop', or 'wait'."
            )
        )
    )

    # Create the agent session with filler detection enabled by default
    session = AgentSession(
        stt=stt_provider,
        tts=tts_provider,
        vad=vad_provider,
        llm=llm_provider,
        chat_ctx=initial_ctx,
        allow_interruptions=True,  # Enable interruptions
        turn_detection="vad",  # Use VAD for turn detection
    )

    # Start the session
    session.start(ctx.room, participant)
    
    logger.info("")
    logger.info("=" * 80)
    logger.info("AGENT READY - Start speaking!")
    logger.info("=" * 80)
    logger.info("")
    logger.info("Watch the logs below for filler detection messages:")
    logger.info("  'transcript is filler-only while agent speaking -> ignore'")
    logger.info("  'accepted interruption while agent speaking'")
    logger.info("")

    # Initial greeting
    greeting = (
        "Hi! I'm testing filler detection. I'll talk for a bit, and you can try "
        "interrupting me with words like umm, stop, or hello to see what happens."
    )
    session.say(greeting, allow_interruptions=True)

    # Keep the agent running
    await asyncio.sleep(1)
    
    # Say something longer so user can interrupt
    test_speech = (
        "Now I'm going to speak for a while. Try saying umm or haan while I'm talking. "
        "Those should be ignored. But if you say stop or wait or hello, that should interrupt me. "
        "Go ahead and try it now."
    )
    session.say(test_speech, allow_interruptions=True)

    # Keep session alive
    await session.aclose()


if __name__ == "__main__":
    logger.info("Starting LiveKit Agent with Filler Detection...")
    logger.info("")
    logger.info("SETUP REQUIRED:")
    logger.info("  1. Start LiveKit server (or use LiveKit Cloud)")
    logger.info("  2. Set environment variables:")
    logger.info("     - LIVEKIT_URL=wss://your-server.livekit.cloud")
    logger.info("     - LIVEKIT_API_KEY=your-api-key")
    logger.info("     - LIVEKIT_API_SECRET=your-api-secret")
    logger.info("     - OPENAI_API_KEY=your-openai-key (for LLM/TTS)")
    logger.info("     - DEEPGRAM_API_KEY=your-deepgram-key (for STT)")
    logger.info("")
    logger.info("Optional: Configure filler detection")
    logger.info("  - MULTI_LANG_IGNORED_WORDS_JSON='{\"english\": [\"uh\", \"umm\"], \"hindi\": [\"haan\"]}'")
    logger.info("  - INTERRUPT_CONFIDENCE_THRESHOLD=0.65")
    logger.info("")
    
    # Run the agent
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
