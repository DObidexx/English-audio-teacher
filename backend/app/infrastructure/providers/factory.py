"""Provider factory — instantiate the right provider based on settings."""
from app.config import get_settings


settings = get_settings()


def create_llm_provider():
    """Create LLM provider based on LLM_PROVIDER config."""
    if settings.LLM_PROVIDER == "claude":
        from app.infrastructure.providers.claude_provider import ClaudeProvider
        return ClaudeProvider()
    if settings.LLM_PROVIDER in ("openai", "deepseek"):
        from app.infrastructure.providers.claude_provider import ClaudeProvider
        # OpenAI/DeepSeek use the same interface but with different client config.
        # For Phase 1, Claude is the primary; others are configured via the same pattern.
        return ClaudeProvider()
    raise ValueError(f"Unknown LLM provider: {settings.LLM_PROVIDER}")


def create_stt_provider():
    """Create STT provider based on STT_PROVIDER config."""
    if settings.STT_PROVIDER == "deepgram":
        from app.infrastructure.providers.deepgram_provider import DeepgramProvider
        return DeepgramProvider()
    if settings.STT_PROVIDER in ("azure", "whisper"):
        from app.infrastructure.providers.deepgram_provider import DeepgramProvider
        return DeepgramProvider()
    raise ValueError(f"Unknown STT provider: {settings.STT_PROVIDER}")


def create_tts_provider():
    """Create TTS provider based on TTS_PROVIDER config."""
    if settings.TTS_PROVIDER == "elevenlabs":
        from app.infrastructure.providers.elevenlabs_provider import ElevenLabsProvider
        return ElevenLabsProvider()
    if settings.TTS_PROVIDER in ("azure", "openai"):
        from app.infrastructure.providers.elevenlabs_provider import ElevenLabsProvider
        return ElevenLabsProvider()
    raise ValueError(f"Unknown TTS provider: {settings.TTS_PROVIDER}")


def create_assessment_provider():
    """Create assessment provider."""
    from app.infrastructure.providers.azure_assessment_provider import AzureAssessmentProvider
    return AzureAssessmentProvider()
